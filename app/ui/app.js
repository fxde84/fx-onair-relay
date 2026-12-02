/* FXDE84 Live-Posting – Oberfläche. Spricht mit Python über pywebview (eigenes Fenster) oder HTTP (Browser-Modus). */
'use strict';

// ---------- Verbindung ----------
const SCHL = new URLSearchParams(location.hash.slice(1)).get('schluessel');
const bereit = SCHL ? Promise.resolve() : new Promise(r => {
  if (window.pywebview && window.pywebview.api && window.pywebview.api.zustand) r();
  else window.addEventListener('pywebviewready', () => r(), { once: true });
});
async function api(name, ...args) {
  await bereit;
  if (!SCHL) return window.pywebview.api[name](...args);
  const r = await fetch('/api/' + name, { method: 'POST', headers: { 'X-Schluessel': SCHL, 'Content-Type': 'application/json' }, body: JSON.stringify(args) });
  if (!r.ok) throw new Error('Verbindung zur App: ' + r.status);
  const j = await r.json();
  if (!j.ok) throw new Error(j.fehler);
  return j.wert;
}

// ---------- Helfer ----------
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
function el(tag, attr, ...kinder) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attr || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'klasse') e.className = v;
    else if (k === 'text') e.textContent = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kinder.flat(Infinity)) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : document.createTextNode(String(k)));
  return e;
}
const leeren = (e, ...kinder) => { e.replaceChildren(...kinder.flat(Infinity).filter(Boolean)); return e; };
const NAMEN = { discord: 'Discord', x: 'X', facebook: 'Facebook', instagram: 'Instagram', obs: 'OBS', twitch: 'Twitch', youtube: 'YouTube', kick: 'Kick' };
function meldung(sel, text, art) { const m = $(sel); if (!m) return; m.textContent = text || ''; m.className = 'meldung ' + (art || ''); if (text && art === 'ok') setTimeout(() => { if (m.textContent === text) m.textContent = ''; }, 4000); }
function frage(titel, inhalt, jaText) {
  return new Promise(ok => {
    $('#dl-titel').textContent = titel; leeren($('#dl-text'), inhalt);
    $('#dl-ja').textContent = jaText || 'Ja'; $('#dialog').hidden = false; $('#dl-ja').focus();
    const zu = w => { $('#dialog').hidden = true; $('#dl-ja').onclick = $('#dl-nein').onclick = null; ok(w); };
    $('#dl-ja').onclick = () => zu(true); $('#dl-nein').onclick = () => zu(false);
  });
}
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (!$('#dialog').hidden) $('#dl-nein').click(); else if (!$('#versionen').hidden) versionenSchliessen();
});
async function versuch(f, sel) { try { return await f(); } catch (e) { if (sel) meldung(sel, e.message, 'fehler'); else protokollZeile({ t: e.message, a: 'fehler', z: new Date().toTimeString().slice(0, 8) }); return undefined; } }
function textMitLinks(text, mitFett) {   // sicher: nur Textknoten, Links und Fett
  const teile = []; const re = /(https?:\/\/\S+)|(\*\*[^*\n]+\*\*)/g; let pos = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > pos) teile.push(text.slice(pos, m.index));
    if (m[1]) teile.push(el('a', { href: '#', title: m[1] }, m[1]));
    else teile.push(mitFett ? el('b', {}, m[2].slice(2, -2)) : m[2]);
    pos = m.index + m[0].length;
  }
  if (pos < text.length) teile.push(text.slice(pos));
  return teile;
}

// ---------- Navigation ----------
let seite = 'uebersicht';
function zeigeSeite(s) {
  seite = s;
  $$('.nav-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.seite === s));
  $$('.seite').forEach(x => x.hidden = x.id !== 's-' + s);
  if (s === 'protokoll') { prGesehen = prLetzte; prZahl(); const p = $('#pr-inhalt'); p.scrollTop = p.scrollHeight; }
  if (s === 'verlauf') verlaufLaden();
  if (s === 'einstellungen') einstellungenLaden();
  if (s === 'vorlagen') vorlagenLaden();
  if (s === 'einrichtung') einrichtungFuellen(true);
}
$$('.nav-knopf').forEach(k => k.addEventListener('click', () => zeigeSeite(k.dataset.seite)));
$('#protokoll-leiste').addEventListener('click', () => zeigeSeite('protokoll'));

// ---------- Zustand ----------
let Z = null, E = null;
const STATUS = { wartet: 'wartet auf die Wartezeit', postet: 'postet gerade …', gepostet: 'gepostet', teilweise: 'teilweise gepostet', fehler: 'Fehler beim Posten',
  nichts: 'nichts gepostet (keine Plattform bereit)', abgebrochen: 'abgebrochen – Stream war vor Ablauf der Wartezeit vorbei', zu_spaet: 'zu spät bemerkt – nicht automatisch gepostet' };
const POST = { ok: ['gepostet', 'ok'], fehler: ['Fehler', 'fehler'], unklar: ['unklar – bitte nachsehen', 'warn'], aus: ['ausgeschaltet', ''], pause: ['pausiert', 'warn'],
  ungeprueft: ['Zugang nicht getestet', 'warn'], ohne_zugang: ['kein Zugang', 'warn'], ohne_bild: ['kein Bild', 'warn'],
  ohne_facebook: ['braucht Facebook-Zugang', 'warn'], facebook_pause: ['Facebook pausiert', 'warn'] };
async function zustandLaden() {
  const z = await versuch(() => api('zustand')); if (!z) return;
  Z = z; uebersicht(); einrichtungFuellen(false);
}
function uebersicht() {
  const o = Z.obs || {};
  $('#ue-obs-punkt').className = 'punkt ' + (o.verbunden ? 'ok' : o.dauerhaft ? 'fehler' : 'warn');
  $('#ue-obs-text').textContent = o.text || '…';
  const tw = Z.twitch || {};
  $('#ue-twitch-zeile').hidden = !tw.angemeldet;
  $('#ue-twitch-punkt').className = 'punkt ' + (tw.verbunden ? 'ok' : !tw.an || !tw.erkennung ? '' : tw.dauerhaft ? 'fehler' : 'warn');
  $('#ue-twitch-text').textContent = !tw.an ? 'aus' : !tw.erkennung ? 'nur Titel/Kategorie' : (tw.text || '…');
  const yt = Z.youtube || {}, kk = Z.kick || {};
  for (const [q, x, da, titel] of [['youtube', yt, yt.angemeldet, yt.titel], ['kick', kk, kk.eingerichtet, kk.titel_spiel]]) {
    $(`#ue-${q}-zeile`).hidden = !da;
    $(`#ue-${q}-punkt`).className = 'punkt ' + (x.verbunden ? 'ok' : !x.an || !x.erkennung ? '' : x.dauerhaft ? 'fehler' : 'warn');
    $(`#ue-${q}-text`).textContent = !x.an ? 'aus' : !x.erkennung ? (titel ? 'nur Titel' : 'Erkennung aus') : (x.text || 'startet …');
  }
  const liefern = [tw.angemeldet && tw.an && tw.titel_spiel && 'Twitch', yt.angemeldet && yt.an && yt.titel && 'YouTube', kk.eingerichtet && kk.an && kk.titel_spiel && 'Kick'].filter(Boolean);
  $('#ns-hinweis').textContent = liefern.length
    ? `Titel und Kategorie kommen beim Posten von ${liefern.join(' / ')}. Die Felder hier gelten nur, wenn dort nichts geliefert wird.` : 'Füllt die Platzhalter {titel} und {spiel}.';
  const s = Z.sitzung, live = s && s.ende == null && ['wartet', 'postet', 'gepostet', 'teilweise', 'fehler', 'nichts', 'zu_spaet', 'abgebrochen'].includes(s.status);
  $('#kopf-version-text').textContent = 'v' + Z.version;
  $('#kopf-update').hidden = !(Z.update && Z.update.status === 'neu');
  $('#kopf-version').title = Z.update && Z.update.status === 'neu' ? `Neue Version ${Z.update.neu} verfügbar – Klick für Details` : 'Versionen und Updates';
  const lm = $('#live-marke');
  lm.className = 'live-marke' + (live ? (s.status === 'wartet' ? ' wartet' : ' live') : '');
  const erkennt = o.verbunden || [tw, yt, kk].some(x => x.verbunden);
  lm.textContent = live ? (s.status === 'wartet' ? `live · post in ${s.wartet_noch} s` : 'LIVE') : (erkennt ? 'nicht live' : 'OBS nicht verbunden');
  const box = $('#ue-sitzung');
  if (!s) leeren(box, el('p', { klasse: 'gedimmt' }, 'Noch kein Stream erkannt.'));
  else {
    const posts = Object.entries(s.posts || {});
    leeren(box,
      el('p', {}, el('b', {}, live ? 'Läuft seit ' : 'Letzter Stream: '), s.start_text, s.ende != null ? ' (beendet)' : ''),
      el('p', { id: 'ue-status', klasse: 'zustand ' + (s.status === 'gepostet' ? 'ok' : ['fehler', 'teilweise', 'abgebrochen', 'zu_spaet'].includes(s.status) ? 'warn' : '') },
        live && s.status === 'abgebrochen' ? 'läuft wieder – für diesen Stream wurde noch nichts gepostet' : (STATUS[s.status] || s.status), s.status === 'wartet' ? ` (noch ${s.wartet_noch} s)` : ''),
      posts.length ? el('ul', { klasse: 'posts' }, posts.map(([p, v]) => {
        const [t, k] = POST[v.s] || [v.s, ''];
        return el('li', { 'data-post': p }, el('b', {}, NAMEN[p] || p), el('span', { klasse: 'zustand ' + k }, t), v.zeit ? el('span', { klasse: 'gedimmt klein' }, v.zeit) : null,
          v.fehler ? el('span', { klasse: 'gedimmt klein' }, v.fehler) : null,
          v.s === 'unklar' ? [el('button', { klasse: 'knopf-text', onclick: () => klaeren(p, true) }, 'ist angekommen'), el('button', { klasse: 'knopf-text', onclick: () => klaeren(p, false) }, 'fehlt')] : null,
          live && ['fehler', 'ungeprueft', 'ohne_zugang', 'pause', 'aus', 'ohne_bild', 'ohne_facebook', 'facebook_pause'].includes(v.s) && Z.plattformen[p] && Z.plattformen[p].bereit ? el('button', { klasse: 'knopf knopf-rand klein', 'data-jetzt': p, onclick: () => jetztPosten(p) }, 'Jetzt posten') : null);
      })) : null,
      live && ['zu_spaet', 'nichts', 'abgebrochen'].includes(s.status) ? el('div', { klasse: 'knopfreihe' }, el('button', { klasse: 'knopf knopf-rand', id: 'ue-jetzt', onclick: () => jetztPosten(null) }, 'Jetzt posten')) : null);
  }
  const pl = $('#ue-plattformen'); leeren(pl, Object.entries(Z.plattformen).map(([p, x]) => plattformKarte(p, x)));
  videosZeigen();
}
const ARTNAME = { live: 'Live-Start', video: 'Neues Video', short: 'Neuer Short', premiere: 'Premiere' };
const ARTWANN = { video: 'bei jedem neuen Video', short: 'bei jedem neuen Short', premiere: 'bei jeder Premiere, sobald sie startet' };
function videosZeigen() {
  const v = Z.videos || {}, karte = $('#ue-videos'); karte.hidden = !v.an; if (!v.an) return;
  const t = $('#ue-videos-text'); t.textContent = v.text || '…'; t.className = 'zustand ' + (v.verbunden ? 'ok' : v.dauerhaft ? 'fehler' : 'warn');
  const offen = Object.values(Z.meldungen || {}).every(m => !Object.values(m).some(x => x.an));
  leeren($('#ue-videos-liste'), offen ? el('p', { klasse: 'zustand warn klein' }, 'Noch keine Plattform für Videos, Shorts oder Premieren eingeschaltet – siehe Einrichtung → 9 · Einschalten.') : null,
    (v.liste || []).length ? v.liste.map(x => {
      const posts = Object.entries(x.posts || {}).filter(([, s]) => s.s !== 'aus');
      const nochmal = posts.some(([, s]) => !['ok', 'unklar'].includes(s.s));
      return el('div', { klasse: 'video-zeile', 'data-video': x.id },
        el('div', {}, el('b', {}, ARTNAME[x.art] + ': '), el('span', { title: x.link }, '„' + x.titel + '“'), el('span', { klasse: 'gedimmt klein' }, ' · ' + x.zeit)),
        el('ul', { klasse: 'posts' }, posts.length ? posts.map(([p, s]) => { const [tx, k] = POST[s.s] || [s.s, '']; return el('li', { 'data-vpost': p }, el('b', {}, NAMEN[p] + ' '), el('span', { klasse: 'zustand ' + k }, tx),
            s.s === 'unklar' ? [el('button', { klasse: 'knopf-text', onclick: () => videoKlaeren(x.id, p, true) }, 'ist angekommen'), el('button', { klasse: 'knopf-text', onclick: () => videoKlaeren(x.id, p, false) }, 'fehlt')] : null); })
          : el('li', { klasse: 'gedimmt klein' }, 'auf keiner Plattform eingeschaltet')),
        nochmal ? el('button', { klasse: 'knopf knopf-rand klein', 'data-nochmal': x.id, onclick: () => videoNochmal(x.id) }, 'Nochmal senden (nur wo es nicht geklappt hat)') : null);
    }) : el('p', { klasse: 'gedimmt klein' }, 'Noch kein neues Video erkannt.'));
}
async function videoNochmal(vid) {
  if (!await frage('Nochmal senden?', el('p', {}, 'Das Video wird auf den Plattformen gesendet, wo es nicht geklappt hat. Wo es schon gepostet (oder unklar) ist, passiert nichts.'), 'Senden')) return;
  await versuch(() => api('video_nachposten', vid)); await warteAufgabe(); zustandLaden();
}
async function videoKlaeren(vid, p, ja) { await versuch(() => api('video_unklar_klaeren', vid, p, ja)); zustandLaden(); }
function plattformKarte(p, x) {
  const darf = x.zugang && x.geprueft;
  const zust = x.bereit ? ['bereit – postet beim nächsten Live-Start', 'ok'] : !x.zugang ? ['kein Zugang – siehe Einrichtung', 'warn'] : !x.geprueft ? ['Zugang noch nicht getestet', 'warn']
    : x.pause ? ['pausiert – sendet nichts', 'warn'] : x.an ? [x.grund || 'nicht bereit', 'warn'] : ['ausgeschaltet', ''];
  return el('div', { klasse: 'karte plattform-karte', 'data-plattform': p },
    el('div', { klasse: 'zeile-kopf' }, el('h2', {}, x.name), el('span', { klasse: 'zustand ' + zust[1], 'data-zustand': p }, zust[0])),
    el('label', { klasse: 'schalter', title: darf ? '' : 'Erst Zugang eintragen und testen' },
      el('input', { type: 'checkbox', 'data-an': p, checked: x.an, disabled: !darf && !x.an, onchange: e => schalten(p, e.target) }), 'Beim Live-Start posten'),
    el('label', { klasse: 'schalter' }, el('input', { type: 'checkbox', klasse: 'pause', 'data-pause': p, checked: x.pause, onchange: e => pausieren(p, e.target) }), 'Pausieren'),
    x.geprueft ? el('p', { klasse: 'gedimmt klein' }, 'Getestet: ', x.geprueft.zeit, ' · ', x.geprueft.info) : null);
}
async function schalten(p, box) {
  const an = box.checked;
  if (an && !await frage(`${NAMEN[p]} einschalten?`, el('p', {}, `Ab jetzt postet die App beim Live-Start automatisch auf ${NAMEN[p]}. Tipp: vorher „So würde gepostet“ ausprobieren.`), 'Einschalten')) { box.checked = false; return; }
  const z = await versuch(() => api('plattform_schalten', p, an)); if (z) { Z = z; uebersicht(); einrichtungFuellen(false); } else box.checked = !an;
}
async function pausieren(p, box) { const z = await versuch(() => api('pause_setzen', p, box.checked)); if (z) { Z = z; uebersicht(); } }
async function jetztPosten(p) {
  if (!await frage('Jetzt posten?', el('p', {}, p ? `Für den laufenden Stream jetzt auf ${NAMEN[p]} posten.` : 'Für den laufenden Stream jetzt auf alle bereiten Plattformen posten (schon Gepostetes wird übersprungen).'), 'Jetzt posten')) return;
  await versuch(() => api('jetzt_posten', p)); setTimeout(zustandLaden, 600);
}
async function klaeren(p, ja) { await versuch(() => api('unklar_klaeren', p, ja)); zustandLaden(); }
$('#ue-obs-neu').addEventListener('click', () => versuch(() => api('obs_neu_verbinden')));

// Nächster Stream
$('#ns-speichern').addEventListener('click', () => versuch(async () => {
  E = await api('einstellungen_speichern', { stream: { titel: $('#ns-titel').value, spiel: $('#ns-spiel').value } }); meldung('#ns-meldung', 'Gespeichert', 'ok');
}, '#ns-meldung'));

// Trockenlauf
$('#trocken-knopf').addEventListener('click', () => versuch(async () => {
  const art = $('#trocken-art').value, r = await api('trockenlauf', art);
  leeren($('#trocken-ergebnis'), el('div', { klasse: 'trocken' }, r.plattformen.map(x => el('div', { klasse: 'trocken-eintrag', 'data-trocken': x.plattform },
    el('b', {}, x.name, ': '), el('span', { klasse: 'zustand ' + (x.bereit ? 'ok' : 'warn') }, x.bereit ? 'würde posten' : 'würde nicht posten – ' + x.grund),
    x.bild ? el('span', { klasse: 'gedimmt klein' }, ' · ' + (x.bild === true || art === 'live' ? 'mit Bild' : x.bild)) : null,
    el('pre', {}, x.text || '(leer)'), x.hinweise.map(h => el('div', { klasse: 'zustand warn klein' }, '⚠ ' + h)))),
    el('p', { klasse: 'gedimmt klein' }, art === 'live' ? `Gepostet würde ${r.wartezeit} s nach dem Live-Start. Nichts wurde gesendet.`
      : `Beispiel: „${r.video.titel}“. Gepostet wird ${ARTWANN[art]}. Nichts wurde gesendet.`)));
}));

// ---------- Einrichtung ----------
let eiGefuellt = false;
async function einrichtungFuellen(felder) {
  if (!Z) return;
  if (felder || !eiGefuellt) {
    E = await versuch(() => api('einstellungen')); if (!E) return; eiGefuellt = true;
    $('#ei-twitch-client').value = E.twitch.client_id || '';
    $('#ei-twitch-an').checked = E.twitch.an; $('#ei-twitch-erkennung').checked = E.twitch.erkennung; $('#ei-twitch-titel').checked = E.twitch.titel_spiel;
    $('#ei-youtube-client').value = E.youtube.client_id || ''; $('#ei-youtube-intervall').value = E.youtube.intervall;
    $('#ei-youtube-an').checked = E.youtube.an; $('#ei-youtube-erkennung').checked = E.youtube.erkennung; $('#ei-youtube-titel').checked = E.youtube.titel;
    $('#ei-youtube-videos').checked = E.youtube.videos; $('#ei-youtube-video-intervall').value = E.youtube.video_intervall;
    $('#ei-kick-client').value = E.kick.client_id || ''; $('#ei-kick-kanal').value = E.kick.slug || ''; $('#ei-kick-intervall').value = E.kick.intervall;
    $('#ei-kick-an').checked = E.kick.an; $('#ei-kick-erkennung').checked = E.kick.erkennung; $('#ei-kick-titel').checked = E.kick.titel_spiel;
    $('#ei-obs-host').value = E.obs.host; $('#ei-obs-port').value = E.obs.port; $('#ei-kanal').value = E.stream.kanal;
    $('#ns-titel').value = E.stream.titel; $('#ns-spiel').value = E.stream.spiel;
    leeren($('#ei-links'), Object.entries(E.stream_plattformen).map(([k, n]) => el('div', { klasse: 'plattform-zeile' },
      el('label', { klasse: 'haken' }, el('input', { type: 'checkbox', 'data-sp': k, checked: E.stream.plattformen.includes(k) }), n),
      el('input', { 'data-link': k, value: E.stream.links[k] || '', placeholder: `https://… (${n}-Kanal)`, 'aria-label': `Link ${n}` }),
      el('label', { klasse: 'haken klein', title: 'Dieser Link wird für {link} benutzt' }, el('input', { type: 'radio', name: 'hauptlink', value: k, checked: E.stream.hauptlink === k }), 'für {link}'))));
  }
  const tf = $('#ei-tresor-fehler'); tf.hidden = !Z.tresor_fehler; tf.textContent = Z.tresor_fehler || '';
  const stand = {
    obs: Z.obs.verbunden ? ['verbunden', 'ok'] : Z.obs_geprueft ? ['getestet, gerade nicht verbunden', 'warn'] : ['noch nicht getestet', 'warn'],
    discord: Z.plattformen.discord.geprueft ? ['getestet ✔', 'ok'] : Z.plattformen.discord.zugang ? ['vorhanden – bitte testen', 'warn'] : ['fehlt', 'fehler'],
    x: Z.plattformen.x.geprueft ? ['getestet ✔', 'ok'] : Z.plattformen.x.zugang ? ['vorhanden – bitte testen', 'warn'] : ['fehlt', 'fehler'],
  };
  for (const p of ['facebook', 'instagram']) {
    const x = Z.plattformen[p];
    stand[p] = x.geprueft ? [NAMEN[p] + ' getestet ✔', 'ok'] : x.zugang ? [NAMEN[p] + ' – bitte testen', 'warn'] : [NAMEN[p] + ' fehlt', ''];
  }
  if (Z.obs_passwort && !Z.obs_geprueft) stand.obs = ['Passwort vorhanden – bitte testen', 'warn'];
  const tw = Z.twitch || {};
  stand.twitch = tw.angemeldet ? [tw.verbunden ? 'verbunden' : tw.an ? 'angemeldet' : 'angemeldet, aus', tw.dauerhaft ? 'fehler' : 'ok'] : ['nicht angemeldet', ''];
  $('#ei-twitch-an').disabled = !tw.angemeldet;
  const yt = Z.youtube || {}, kk = Z.kick || {};
  stand.youtube = yt.angemeldet ? [yt.verbunden ? 'verbunden' : yt.an ? 'angemeldet' : 'angemeldet, aus', yt.dauerhaft ? 'fehler' : 'ok']
    : yt.unvollstaendig ? ['Anmeldung nicht abgeschlossen – „Testen“', 'fehler'] : ['nicht angemeldet', ''];
  stand.kick = kk.geprueft ? [kk.verbunden ? 'verbunden' : kk.an ? 'getestet ✔' : 'getestet, aus', kk.dauerhaft ? 'fehler' : 'ok'] : kk.eingerichtet ? ['gespeichert – bitte testen', 'warn'] : ['nicht eingerichtet', ''];
  $('#ei-youtube-an').disabled = !yt.angemeldet; $('#ei-kick-an').disabled = !kk.geprueft;
  const strOk = E && E.stream.kanal && Object.values(E.stream.links).some(Boolean);
  stand.stream = strOk ? ['ausgefüllt', 'ok'] : ['noch leer', 'warn'];
  for (const [k, [t, a]] of Object.entries(stand)) { const m = $(`#ei-${k}-stand`); m.textContent = t; m.className = 'marke-stand ' + a; }
  // Pflicht: eine Live-Erkennung (OBS – oder OBS aus und Twitch/YouTube/Kick an), mindestens eine getestete Plattform, Kanal.
  const einePlattform = Object.values(Z.plattformen).some(x => x.geprueft);
  const andereErkennung = E && !E.obs.an && [tw.angemeldet && tw.an && tw.erkennung, yt.angemeldet && yt.an && yt.erkennung, kk.geprueft && kk.an && kk.erkennung].some(Boolean);
  const offen = [stand.obs[1] !== 'ok' && !andereErkennung && 'obs', !einePlattform && 'discord', stand.stream[1] !== 'ok' && 'stream'].filter(Boolean);
  $$('.schritt').forEach(s => s.classList.toggle('naechster', s.dataset.schritt === offen[0]));
  const zahl = $('#ei-offen'); zahl.hidden = !offen.length; zahl.textContent = offen.length;
  leeren($('#ei-schalter'), Object.entries(Z.plattformen).map(([p, x]) => plattformKarte(p, x)));
  $('#ei-youtube-videos').disabled = !yt.angemeldet;
  discordZiele(); videoMatrix();
}
function discordZiele() {
  const ziele = Z.discord_ziele || [];
  leeren($('#ei-dz-liste'), ziele.map(z => el('div', { klasse: 'dz-zeile', 'data-ziel': z.id },
    el('b', {}, z.name),
    el('span', { klasse: 'zustand ' + (z.geprueft ? 'ok' : z.webhook ? 'warn' : 'fehler') }, z.geprueft ? 'getestet ✔' : z.webhook ? 'bitte testen' : 'kein Webhook'),
    el('span', { klasse: 'gedimmt klein' }, z.fuer.length ? 'für: ' + z.fuer.map(a => ARTNAME[a]).join(', ') : 'noch keiner Meldung zugeordnet'),
    z.id !== '1' ? el('button', { klasse: 'knopf-text', 'data-dz-testen': z.id, onclick: () => zielTesten(z) }, 'Testen') : null,
    el('button', { klasse: 'knopf-text', onclick: () => zielAendern(z) }, z.id === '1' ? 'Umbenennen' : 'Ändern'),
    z.id !== '1' ? el('button', { klasse: 'knopf-text', 'data-dz-loeschen': z.id, onclick: () => zielLoeschen(z) }, 'Löschen') : null)));
  for (const s of $$('[data-dz-art]')) {
    const art = s.dataset.dzArt, aktiv = art === 'live' ? (E.plattformen.discord.ziel || '1') : (E.meldungen[art].discord_ziel || '1');
    leeren(s, ziele.map(z => el('option', { value: z.id, selected: z.id === aktiv }, z.name + (z.geprueft ? '' : ' (nicht getestet)'))));
  }
}
function dzErgebnis(t, k) { const r = $('#ei-dz-ergebnis'); r.textContent = t; r.className = 'ergebnis ' + (k || ''); }
async function dzVersuch(f) { try { await f(); } catch (e) { dzErgebnis(e.message, 'fehler'); } }
$('#ei-dz-anlegen').addEventListener('click', () => dzVersuch(async () => {
  Z = await api('discord_ziel_anlegen', $('#ei-dz-name').value, $('#ei-dz-webhook').value);
  $('#ei-dz-webhook').value = ''; $('#ei-dz-name').value = ''; dzErgebnis('Kanal angelegt. Jetzt „Testen“ klicken.', 'ok'); eiGefuellt = false; await einrichtungFuellen(true);
}));
async function zielTesten(z) {
  await dzVersuch(async () => {
    dzErgebnis(`Teste „${z.name}“ …`); const s = await api('discord_ziel_testen', z.id); if (s && s.ok === false) throw new Error(s.fehler);
    const a = await warteAufgabe(); dzErgebnis(a.text || (a.ok ? 'OK' : 'Fehler'), a.ok ? 'ok' : 'fehler'); await zustandLaden(); await einrichtungFuellen(false);
  });
}
async function zielAendern(z) {
  const name = el('input', { value: z.name, maxlength: 40, id: 'dz-neu-name' });
  const hook = z.id === '1' ? null : el('input', { type: 'password', id: 'dz-neu-webhook', placeholder: 'leer lassen = Webhook behalten', autocomplete: 'off' });
  if (!await frage(`Kanal „${z.name}“ ändern`, [el('label', { klasse: 'feld' }, 'Name ', name), hook ? el('label', { klasse: 'feld' }, 'Neue Webhook-URL ', hook) : null,
    z.id === '1' ? el('p', { klasse: 'gedimmt klein' }, 'Den Webhook des Hauptkanals änderst du oben.') : null], 'Speichern')) return;
  await dzVersuch(async () => { Z = await api('discord_ziel_aendern', z.id, name.value, hook ? hook.value : ''); dzErgebnis('Gespeichert.', 'ok'); eiGefuellt = false; await einrichtungFuellen(true); });
}
async function zielLoeschen(z) {
  if (!await frage(`Kanal „${z.name}“ löschen?`, el('p', {}, 'Der Webhook wird aus der App gelöscht (in Discord bleibt er bestehen). Meldungen, die in diesen Kanal gingen, gehen danach in den Hauptkanal.'), 'Löschen')) return;
  await dzVersuch(async () => { Z = await api('discord_ziel_loeschen', z.id); dzErgebnis('Gelöscht.', 'ok'); eiGefuellt = false; await einrichtungFuellen(true); });
}
$$('[data-dz-art]').forEach(s => s.addEventListener('change', () => dzVersuch(async () => {
  const art = s.dataset.dzArt;
  E = await api('einstellungen_speichern', art === 'live' ? { plattformen: { discord: { ziel: s.value } } } : { meldungen: { [art]: { discord_ziel: s.value } } });
  dzErgebnis(`${ARTNAME[art]} geht jetzt in „${s.selectedOptions[0].textContent}“.`, 'ok'); await zustandLaden(); await einrichtungFuellen(false);
})));
function videoMatrix() {
  const m = Z.meldungen || {}, v = Z.videos || {};
  leeren($('#ei-video-matrix'),
    !v.an ? el('p', { klasse: 'gedimmt klein' }, 'Erst unter „6 · YouTube“ den Haken „Neue Videos, Shorts und Premieren melden“ setzen. Einschalten kannst du die Plattformen trotzdem schon.') : null,
    el('table', { klasse: 'matrix' }, el('tr', {}, el('th', {}, 'Plattform'), el('th', { klasse: 'mitte' }, 'Neues Video'), el('th', { klasse: 'mitte' }, 'Neuer Short'), el('th', { klasse: 'mitte' }, 'Premiere')),
      Object.keys(Z.plattformen).map(p => el('tr', {}, el('td', {}, NAMEN[p]), ['video', 'short', 'premiere'].map(art => {
        const x = (m[art] || {})[p] || {};
        return el('td', { klasse: 'mitte', title: x.an && !x.bereit ? x.grund : '' },
          el('input', { type: 'checkbox', 'data-vm': `${art}-${p}`, checked: !!x.an, onchange: ev => videoSchalten(art, p, ev.target) }),
          x.an && !x.bereit ? el('span', { klasse: 'zustand warn klein' }, ' ' + x.grund) : null);
      })))),
    el('p', { klasse: 'gedimmt klein' }, 'Pausen und Zugangstests gelten für alle Meldungen. Instagram nimmt bei Videos das Vorschaubild des Videos.'));
}
async function videoSchalten(art, p, box) {
  const an = box.checked;
  if (an && !await frage(`${NAMEN[p]}: ${ARTNAME[art]} einschalten?`, el('p', {}, `Ab jetzt postet die App ${ARTWANN[art]} automatisch auf ${NAMEN[p]}. Tipp: vorher in der Übersicht „So würde gepostet“ mit „${ARTNAME[art]}“ ausprobieren.`), 'Einschalten')) { box.checked = false; return; }
  try { E = await api('einstellungen_speichern', { meldungen: { [art]: { plattformen: { [p]: an } } } }); dzErgebnis('', ''); }
  catch (e) { box.checked = !an; await frage('Geht noch nicht', el('p', {}, e.message), 'OK'); }
  await zustandLaden(); await einrichtungFuellen(false);
}
$('#ei-youtube-videos').addEventListener('change', e => speichernMitFehler('youtube', async () => {
  try { E = await api('einstellungen_speichern', { youtube: { videos: e.target.checked } }); } catch (f) { e.target.checked = !e.target.checked; throw f; }
  const r = $('#ei-youtube-ergebnis'); r.textContent = e.target.checked ? 'Videos, Shorts und Premieren werden gemeldet. Beim ersten Mal merkt sich die App die vorhandenen.' : 'Videos, Shorts und Premieren werden nicht mehr gemeldet.'; r.className = 'ergebnis ok';
  await zustandLaden(); await einrichtungFuellen(false);
}));
$('#ei-youtube-video-intervall').addEventListener('change', e => speichernMitFehler('youtube', async () => {
  E = await api('einstellungen_speichern', { youtube: { video_intervall: e.target.value } });
  const r = $('#ei-youtube-ergebnis'); r.textContent = `Abstand für Videos gespeichert: ${E.youtube.video_intervall} s.`; r.className = 'ergebnis ok';
}));
async function warteAufgabe() {
  for (let i = 0; i < 300; i++) { const a = await api('aufgabe_status'); if (!a.laeuft) return a; await new Promise(r => setTimeout(r, 300)); }
  return { ok: false };
}
async function speichernMitFehler(p, f) {
  try { await f(); } catch (e) { const r = $(`#ei-${p}-ergebnis`); r.textContent = e.message; r.className = 'ergebnis fehler'; }
}
$$('[data-speichern]').forEach(k => k.addEventListener('click', () => speichernMitFehler(k.dataset.speichern, async () => {
  const p = k.dataset.speichern, r = $(`#ei-${p}-ergebnis`), werte = {};
  r.textContent = ''; r.className = 'ergebnis';
  if (p === 'obs') {
    await api('einstellungen_speichern', { obs: { host: $('#ei-obs-host').value, port: $('#ei-obs-port').value } });
    werte.passwort = $('#ei-obs-passwort').value;
    if (werte.passwort) Z = await api('zugang_speichern', 'obs', werte);
  } else {
    $$(`input[id^="ei-${p}-"]`).forEach(i => { werte[i.id.slice(`ei-${p}-`.length)] = i.value; });
    Z = await api('zugang_speichern', p, werte);
  }
  $$(`input[id^="ei-${p}-"]`).filter(i => i.type === 'password').forEach(i => { i.value = ''; });   // Werte nicht im Fenster stehen lassen
  r.textContent = 'Gespeichert. Jetzt testen.'; r.className = 'ergebnis ok';
  await zustandLaden();
})));
$$('[data-testen]').forEach(k => k.addEventListener('click', () => speichernMitFehler(k.dataset.testen, async () => {
  const p = k.dataset.testen, r = $(`#ei-${p}-ergebnis`);
  r.textContent = 'Teste …'; r.className = 'ergebnis';
  const s = await api('zugang_testen', p);
  if (s && s.ok === false) throw new Error(s.fehler);
  const a = await warteAufgabe(); await zustandLaden();
  r.textContent = a.text || (a.ok ? 'OK' : 'Fehler – siehe Protokoll');
  r.className = 'ergebnis ' + (a.ok ? 'ok' : 'fehler');
})));
$('#ei-meta-suchen').addEventListener('click', () => speichernMitFehler('facebook', async () => {
  const r = $('#ei-facebook-ergebnis'); r.textContent = 'Suche …'; r.className = 'ergebnis';
  const seiten = await api('meta_seiten_suchen', $('#ei-meta-token').value);
  $('#ei-meta-token').value = '';   // Token nicht im Fenster stehen lassen
  r.textContent = seiten.length ? `${seiten.length} Seite(n) gefunden – bitte wählen.` : 'Keine Seite gefunden. Ist der Systemnutzer der Seite zugewiesen?';
  r.className = 'ergebnis ' + (seiten.length ? 'ok' : 'fehler');
  leeren($('#ei-meta-liste'), seiten.length ? el('div', { klasse: 'meta-liste' },
    seiten.map((s, i) => el('label', {}, el('input', { type: 'radio', name: 'meta-seite', value: s.id, checked: i === 0 }), el('b', {}, s.name),
      el('span', { klasse: 'gedimmt klein' }, s.ig ? `Instagram: @${s.ig_name}` : 'kein Instagram-Konto verbunden'))),
    el('label', { klasse: 'haken' }, el('input', { type: 'checkbox', id: 'ei-meta-ig', checked: !!(Z && Z.plattformen.instagram.zugang) }), 'Instagram-Konto mit übernehmen (falls verbunden)'),
    el('p', { klasse: 'gedimmt klein' }, 'Ohne Haken wird ein bisheriger Instagram-Zugang entfernt, wenn er nicht zu dieser Seite gehört. Gleiche Seite wie bisher = nur der Schlüssel wird erneuert, Schalter bleiben.'),
    el('div', { klasse: 'knopfreihe' }, el('button', { klasse: 'knopf knopf-rot', id: 'ei-meta-uebernehmen', onclick: () => speichernMitFehler('facebook', async () => {
      const w = $('input[name=meta-seite]:checked'); if (!w) throw new Error('Bitte eine Seite wählen.');
      const erg = await api('meta_seite_waehlen', w.value, $('#ei-meta-ig').checked); Z = erg; leeren($('#ei-meta-liste'));
      const m = erg.meta_ergebnis || {}, neu = m.facebook === 'neu' || m.instagram === 'neu' || m.instagram === 'entfernt';
      r.textContent = m.text || 'Übernommen. Jetzt testen.'; r.className = 'ergebnis ' + (neu ? 'warn' : 'ok'); await zustandLaden();
    }) }, 'Übernehmen'))) : null);
}));
$$('[data-loeschen]').forEach(k => k.addEventListener('click', () => speichernMitFehler(k.dataset.loeschen, async () => {
  const p = k.dataset.loeschen;
  if (!await frage(`${NAMEN[p]}: Zugang löschen?`, el('p', {}, 'Die gespeicherten Werte werden aus der Windows-Anmeldeinformationsverwaltung entfernt. Die Plattform postet danach nicht mehr.'), 'Löschen')) return;
  Z = await api('zugang_loeschen', p); await zustandLaden();
})));
$$('[data-link]').forEach(k => { if (k.tagName === 'BUTTON') k.addEventListener('click', () => versuch(() => api('link_oeffnen', k.dataset.link))); });
// Twitch
async function twitchWarten() {
  for (let i = 0; i < 900; i++) {
    const s = await api('twitch_anmelde_status'); const r = $('#ei-twitch-ergebnis');
    r.textContent = s.text; r.className = 'ergebnis ' + (s.status === 'ok' ? 'ok' : s.status === 'wartet' ? '' : 'fehler');
    $('#ei-twitch-code').hidden = s.status !== 'wartet'; $('#ei-twitch-code-text').textContent = s.code || '';
    if (s.status !== 'wartet') { eiGefuellt = false; await zustandLaden(); await einrichtungFuellen(true); return; }
    await new Promise(r => setTimeout(r, 2000));
  }
}
$('#ei-twitch-anmelden').addEventListener('click', () => speichernMitFehler('twitch', async () => {
  const s = await api('twitch_anmelden_start', $('#ei-twitch-client').value);
  $('#ei-twitch-code').hidden = false; $('#ei-twitch-code-text').textContent = s.code; twitchWarten();
}));
$('#ei-twitch-seite').addEventListener('click', () => versuch(() => api('twitch_seite_oeffnen')));
$('#ei-twitch-testen').addEventListener('click', () => speichernMitFehler('twitch', async () => {
  const r = $('#ei-twitch-ergebnis'); r.textContent = 'Teste …'; r.className = 'ergebnis';
  const s = await api('twitch_testen'); if (s && s.ok === false) throw new Error(s.fehler);
  const a = await warteAufgabe(); r.textContent = a.text || (a.ok ? 'OK' : 'Fehler'); r.className = 'ergebnis ' + (a.ok ? 'ok' : 'fehler'); await zustandLaden();
}));
$('#ei-twitch-abmelden').addEventListener('click', () => speichernMitFehler('twitch', async () => {
  if (!await frage('Bei Twitch abmelden?', el('p', {}, 'Die Anmeldung wird gelöscht und bei Twitch widerrufen. Titel/Kategorie und Live-Erkennung über Twitch fallen dann weg.'), 'Abmelden')) return;
  Z = await api('twitch_abmelden'); $('#ei-twitch-ergebnis').textContent = 'Abgemeldet.'; eiGefuellt = false; await einrichtungFuellen(true);
}));
for (const [id, k] of [['#ei-twitch-an', 'an'], ['#ei-twitch-erkennung', 'erkennung'], ['#ei-twitch-titel', 'titel_spiel']])
  $(id).addEventListener('change', e => speichernMitFehler('twitch', async () => { E = await api('einstellungen_speichern', { twitch: { [k]: e.target.checked } }); await zustandLaden(); }));
// YouTube (Anmeldung im Browser bei Google): die App wartet, bis Google den Browser zurückschickt
async function youtubeWarten() {
  for (let i = 0; i < 400; i++) {
    const s = await api('youtube_anmelde_status'); const r = $('#ei-youtube-ergebnis');
    r.textContent = s.text; r.className = 'ergebnis ' + (s.status === 'ok' ? 'ok' : s.status === 'wartet' ? '' : 'fehler');
    $('#ei-youtube-warten').hidden = s.status !== 'wartet';
    if (s.status !== 'wartet') { eiGefuellt = false; await zustandLaden(); await einrichtungFuellen(true); return; }
    await new Promise(r => setTimeout(r, 2000));
  }
}
$('#ei-youtube-anmelden').addEventListener('click', () => speichernMitFehler('youtube', async () => {
  await api('youtube_anmelden_start', $('#ei-youtube-client').value, $('#ei-youtube-secret').value);
  $('#ei-youtube-secret').value = '';   // Schlüssel nicht im Fenster stehen lassen
  $('#ei-youtube-warten').hidden = false; youtubeWarten();
}));
$('#ei-youtube-seite').addEventListener('click', () => versuch(() => api('youtube_seite_oeffnen')));
async function quelleTesten(q) {
  const r = $(`#ei-${q}-ergebnis`); r.textContent = 'Teste …'; r.className = 'ergebnis';
  const s = await api(`${q}_testen`); if (s && s.ok === false) throw new Error(s.fehler);
  const a = await warteAufgabe(); r.textContent = a.text || (a.ok ? 'OK' : 'Fehler'); r.className = 'ergebnis ' + (a.ok ? 'ok' : 'fehler');
  eiGefuellt = false; await zustandLaden(); await einrichtungFuellen(true);
}
$('#ei-youtube-testen').addEventListener('click', () => speichernMitFehler('youtube', () => quelleTesten('youtube')));
$('#ei-youtube-abmelden').addEventListener('click', () => speichernMitFehler('youtube', async () => {
  if (!await frage('Bei YouTube abmelden?', el('p', {}, 'Die Anmeldung wird gelöscht und bei Google widerrufen. Titel und Live-Erkennung über YouTube fallen dann weg. Client-ID und Clientschlüssel bleiben gespeichert (ganz löschen: „Zugang ganz entfernen“).'), 'Abmelden')) return;
  Z = await api('youtube_abmelden'); $('#ei-youtube-ergebnis').textContent = 'Abgemeldet.'; eiGefuellt = false; await einrichtungFuellen(true);
}));
$('#ei-youtube-entfernen').addEventListener('click', () => speichernMitFehler('youtube', async () => {
  if (!await frage('YouTube-Zugang ganz entfernen?', el('p', {}, 'Die Anmeldung wird bei Google widerrufen. Gelöscht werden außerdem Client-ID, Clientschlüssel, Kanal und die gemerkten Videos. Dein Google-Projekt bei Google bleibt bestehen (dort selbst löschen, wenn du es nicht mehr brauchst).'), 'Ganz entfernen')) return;
  Z = await api('youtube_entfernen'); $('#ei-youtube-ergebnis').textContent = 'Zugang ganz entfernt.'; eiGefuellt = false; await einrichtungFuellen(true);
}));
$('#ei-twitch-entfernen').addEventListener('click', () => speichernMitFehler('twitch', async () => {
  if (!await frage('Twitch-Zugang ganz entfernen?', el('p', {}, 'Die Anmeldung wird bei Twitch widerrufen und gelöscht, außerdem die Client-ID. Deine Twitch-App in der Entwicklerkonsole bleibt bestehen.'), 'Ganz entfernen')) return;
  Z = await api('twitch_entfernen'); $('#ei-twitch-ergebnis').textContent = 'Zugang ganz entfernt.'; eiGefuellt = false; await einrichtungFuellen(true);
}));
// Kick (App-Token, kein Login)
$('#ei-kick-speichern').addEventListener('click', () => speichernMitFehler('kick', async () => {
  Z = await api('kick_speichern', $('#ei-kick-client').value, $('#ei-kick-secret').value, $('#ei-kick-kanal').value);
  $('#ei-kick-secret').value = '';
  const r = $('#ei-kick-ergebnis'); r.textContent = 'Gespeichert. Jetzt testen.'; r.className = 'ergebnis ok'; eiGefuellt = false; await einrichtungFuellen(true);
}));
$('#ei-kick-testen').addEventListener('click', () => speichernMitFehler('kick', () => quelleTesten('kick')));
$('#ei-kick-entfernen').addEventListener('click', () => speichernMitFehler('kick', async () => {
  if (!await frage('Kick-Zugang entfernen?', el('p', {}, 'Client-ID, Client-Secret und Kanal werden gelöscht. Titel/Kategorie und Live-Erkennung über Kick fallen dann weg.'), 'Entfernen')) return;
  Z = await api('kick_entfernen'); $('#ei-kick-ergebnis').textContent = 'Entfernt.'; eiGefuellt = false; await einrichtungFuellen(true);
}));
for (const [q, felder] of [['youtube', [['an', 'an'], ['erkennung', 'erkennung'], ['titel', 'titel']]], ['kick', [['an', 'an'], ['erkennung', 'erkennung'], ['titel', 'titel_spiel']]]]) {
  for (const [id, k] of felder)
    $(`#ei-${q}-${id}`).addEventListener('change', e => speichernMitFehler(q, async () => {
      try { E = await api('einstellungen_speichern', { [q]: { [k]: e.target.checked } }); } catch (f) { e.target.checked = !e.target.checked; throw f; }
      await zustandLaden();
    }));
  $(`#ei-${q}-intervall`).addEventListener('change', e => speichernMitFehler(q, async () => {
    E = await api('einstellungen_speichern', { [q]: { intervall: e.target.value } });
    const r = $(`#ei-${q}-ergebnis`); r.textContent = `Abstand gespeichert: ${E[q].intervall} s.`; r.className = 'ergebnis ok';
  }));
}
$('#ei-stream-speichern').addEventListener('click', () => versuch(async () => {
  const links = {}; $$('#ei-links input[data-link]').forEach(i => { links[i.dataset.link] = i.value.trim(); });
  const pl = $$('#ei-links input[data-sp]').filter(i => i.checked).map(i => i.dataset.sp);
  const h = $('#ei-links input[name=hauptlink]:checked');
  E = await api('einstellungen_speichern', { stream: { kanal: $('#ei-kanal').value, links, plattformen: pl, hauptlink: h ? h.value : 'twitch' } });
  meldung('#ei-stream-meldung', 'Gespeichert', 'ok'); einrichtungFuellen(false);
}, '#ei-stream-meldung'));

// ---------- Vorlagen ----------
let voP = 'discord', voArt = 'live', voGespeichert = '', voTimer = null;
async function vorlagenLaden() {
  E = await versuch(() => api('einstellungen')); if (!E) return;
  if (!Z) await zustandLaden();
  vorlageZeigen(voP);
}
function voText(p) { return voArt === 'live' ? E.plattformen[p].text : E.meldungen[voArt].texte[p]; }
function vorlageZeigen(p) {
  voP = p; $$('.reiter-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.vorlage === p));
  $$('.art-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.art === voArt));
  const video = voArt !== 'live';
  leeren($('#vo-platzhalter'), E.platzhalter.filter(x => video || !x.nur_video).map(x => el('button', { klasse: 'chip', title: video ? x.text_video : x.text, 'data-ph': x.name, onclick: () => einfuegen('{' + x.name + '}') }, '{' + x.name + '}')));
  voGespeichert = voText(p); $('#vo-text').value = voGespeichert;
  $('#vo-discord-extra').hidden = p !== 'discord';
  $('#vo-bild-kasten').hidden = video; $('#vo-video-hinweis').hidden = !video;
  if (p === 'discord') {
    const c = video ? E.meldungen[voArt] : E.plattformen.discord;
    $('#vo-rolle').value = c.rolle || ''; $('#vo-ping').checked = !!c.ping;
    $('#vo-ping-text').textContent = { live: 'Rolle beim Live-Start anpingen', video: 'Rolle bei neuen Videos anpingen', short: 'Rolle bei neuen Shorts anpingen', premiere: 'Rolle bei Premieren anpingen' }[voArt];
    const zid = video ? E.meldungen[voArt].discord_ziel : (E.plattformen.discord.ziel || '1'), z = ((Z && Z.discord_ziele) || []).find(x => x.id === zid);
    $('#vo-discord-ziel').textContent = `Geht in den Kanal „${z ? z.name : 'Hauptkanal'}“ – ändern unter Einrichtung → 2 · Discord.`;
  }
  $('#vo-bild-hinweis').textContent = {
    x: 'PNG, JPEG, GIF oder WEBP, höchstens 5 MB. Mit Bild zeigt X keine Linkkarte – der Link bleibt im Text.',
    discord: 'PNG, JPEG, GIF oder WEBP, höchstens 10 MB. Wird als Anhang unter der Nachricht gezeigt.',
    facebook: 'Mit Bild wird es ein Foto-Beitrag (Link steht im Text), ohne Bild ein Beitrag mit Linkkarte. Höchstens 10 MB.',
    instagram: 'PFLICHT für Instagram: JPEG oder PNG, Seitenverhältnis 4:5 bis 1,91:1 (am besten quadratisch, z. B. 1080 × 1080), höchstens 8 MB.' }[p];
  meldung('#vo-meldung', ''); if (!video) bildZeigen(); vorschauHolen();
}
$$('.reiter-knopf').forEach(k => k.addEventListener('click', async () => {
  if ($('#vo-text').value !== voGespeichert && !await frage('Nicht gespeichert', el('p', {}, 'Die Änderungen an dieser Vorlage sind noch nicht gespeichert. Verwerfen?'), 'Verwerfen')) return;
  vorlageZeigen(k.dataset.vorlage);
}));
$$('.art-knopf').forEach(k => k.addEventListener('click', async () => {
  if ($('#vo-text').value !== voGespeichert && !await frage('Nicht gespeichert', el('p', {}, 'Die Änderungen an dieser Vorlage sind noch nicht gespeichert. Verwerfen?'), 'Verwerfen')) return;
  voArt = k.dataset.art; vorlageZeigen(voP);
}));
function einfuegen(t) {
  const f = $('#vo-text'), a = f.selectionStart ?? f.value.length, b = f.selectionEnd ?? a;
  f.value = f.value.slice(0, a) + t + f.value.slice(b); f.focus(); f.selectionStart = f.selectionEnd = a + t.length; vorschauBald();
}
function vorschauBald() { clearTimeout(voTimer); voTimer = setTimeout(vorschauHolen, 250); geaendert(); }
function geaendert() { const d = $('#vo-text').value !== voGespeichert; meldung('#vo-meldung', d ? 'nicht gespeichert' : '', d ? 'fehler' : ''); }
$('#vo-text').addEventListener('input', vorschauBald);
async function vorschauHolen() {
  const p = voP, art = voArt, r = await versuch(() => api('vorschau', p, $('#vo-text').value, null, art)); if (!r || p !== voP || art !== voArt) return;
  const box = $('#vo-vorschau'); box.className = 'vorschau ' + p;
  const bild = r.bild ? await api('bild', p) : null;
  const bildEl = bild ? el('img', { src: bild, alt: 'Bild' }) : null;
  leeren(box, el('div', { klasse: 'absender' }, { discord: 'Webhook', x: '@du', facebook: 'Deine Seite', instagram: '@du' }[p]),
    p === 'instagram' ? (r.vorschaubild ? el('div', { klasse: 'vorschaubild-platz' }, 'Vorschaubild des Videos') : bildEl || el('p', { klasse: 'zustand warn' }, 'Ohne Bild postet Instagram nicht.')) : null,
    p === 'discord' && r.ping ? [el('span', { klasse: 'ping' }, '@Rolle'), '\n'] : null,
    r.text ? textMitLinks(r.text, p === 'discord') : el('span', { klasse: 'gedimmt' }, '(leer)'),
    p !== 'instagram' ? bildEl : null);
  const z = $('#vo-zaehler'); z.textContent = `${r.laenge} / ${r.max} Zeichen` + (p === 'x' ? ' (wie X zählt: Link = 23)' : ''); z.classList.toggle('zu-lang', r.laenge > r.max);
  leeren($('#vo-hinweise'), r.hinweise.map(h => el('li', {}, h)),
    p === 'x' ? el('li', { klasse: 'kosten', style: 'list-style:none;margin-left:-1.2rem' }, `Kosten bei X: ca. ${r.kosten.toFixed(3).replace('.', ',')} $ (${r.kosten_art})`) : null);
}
$('#vo-speichern').addEventListener('click', () => versuch(async () => {
  if (voArt === 'live') {
    const teil = { text: $('#vo-text').value };
    if (voP === 'discord') { teil.rolle = $('#vo-rolle').value; teil.ping = $('#vo-ping').checked; }
    E = await api('einstellungen_speichern', { plattformen: { [voP]: teil } });
  } else {
    const teil = { texte: { [voP]: $('#vo-text').value } };
    if (voP === 'discord') { teil.rolle = $('#vo-rolle').value; teil.ping = $('#vo-ping').checked; }
    E = await api('einstellungen_speichern', { meldungen: { [voArt]: teil } });
  }
  voGespeichert = voText(voP); meldung('#vo-meldung', 'Gespeichert', 'ok'); vorschauHolen();
}, '#vo-meldung'));
$('#vo-zuruecksetzen').addEventListener('click', () => { $('#vo-text').value = voGespeichert; geaendert(); vorschauHolen(); });
$('#vo-ping').addEventListener('change', () => meldung('#vo-meldung', 'nicht gespeichert', 'fehler'));
$('#vo-rolle').addEventListener('input', () => meldung('#vo-meldung', 'nicht gespeichert', 'fehler'));
async function bildZeigen() {
  const url = await versuch(() => api('bild', voP));
  const img = $('#vo-bild-mini'); img.hidden = !url; if (url) img.src = url;
  $('#vo-bild-text').textContent = url ? 'eigenes Bild' : 'kein Bild'; $('#vo-bild-weg').hidden = !url;
}
$('#vo-bild-waehlen').addEventListener('click', () => $('#vo-bild-datei').click());
$('#vo-bild-datei').addEventListener('change', e => {
  const f = e.target.files[0]; if (!f) return;
  const rd = new FileReader();
  rd.onload = () => versuch(async () => { await api('bild_hochladen', voP, rd.result); meldung('#vo-meldung', 'Bild gespeichert', 'ok'); bildZeigen(); vorschauHolen(); }, '#vo-meldung');
  rd.readAsDataURL(f); e.target.value = '';
});
$('#vo-bild-weg').addEventListener('click', () => versuch(async () => { await api('bild_entfernen', voP); bildZeigen(); vorschauHolen(); }, '#vo-meldung'));

// ---------- Protokoll ----------
let prSeit = 0, prLetzte = 0, prGesehen = -1, prFehler = false;
function protokollZeile(z) {
  const nurFehler = $('#pr-nur-fehler').checked;
  const d = el('div', { klasse: 'p-' + z.a, 'data-art': z.a }, el('span', { klasse: 'p-zeit' }, z.z), z.t);
  if (nurFehler && !['fehler', 'warn'].includes(z.a)) d.hidden = true;
  const p = $('#pr-inhalt'), unten = p.scrollHeight - p.scrollTop - p.clientHeight < 40;
  p.append(d); while (p.childElementCount > 3000) p.firstElementChild.remove();
  if (unten) p.scrollTop = p.scrollHeight;
  const l = $('#protokoll-leiste'); l.textContent = `${z.z}  ${z.t}`; l.className = 'protokoll-leiste p-' + z.a;
}
function prZahl() {
  const n = $('#pr-neu'), neu = prGesehen < 0 ? 0 : prLetzte - prGesehen;
  if (seite === 'protokoll') { prGesehen = prLetzte; prFehler = false; }
  n.hidden = seite === 'protokoll' || neu <= 0; n.textContent = neu; n.classList.toggle('rot', prFehler);
}
async function protokollHolen() {
  const zeilen = await versuch(() => api('protokoll', prSeit)); if (!zeilen) return;
  for (const z of zeilen) { protokollZeile(z); prSeit = z.n + 1; if (prGesehen >= 0 && z.a === 'fehler') prFehler = true; }
  prLetzte = prSeit; if (prGesehen < 0) prGesehen = prLetzte; prZahl();
}
$('#pr-nur-fehler').addEventListener('change', e => $$('#pr-inhalt > div').forEach(d => { d.hidden = e.target.checked && !['fehler', 'warn'].includes(d.dataset.art); }));
$('#pr-ordner').addEventListener('click', () => versuch(() => api('ordner_oeffnen', 'protokolle')));

// ---------- Verlauf ----------
const ARTEN = { start: 'Live-Start', stop: 'Ende', post: 'Post', test: 'Test', einstellung: 'Einstellung', trockenlauf: 'Trockenlauf', video: 'Video' };
async function verlaufLaden() {
  const v = await versuch(() => api('verlauf', 300)); if (!v) return;
  leeren($('#vl-inhalt'), v.length ? v.map(x => el('tr', { klasse: x.ok ? '' : 'fehler' }, el('td', {}, x.zeit.replace('T', ' ')), el('td', {}, ARTEN[x.art] || x.art), el('td', {}, x.text)))
    : el('tr', {}, el('td', { colspan: 3, klasse: 'gedimmt' }, 'Noch nichts passiert.')));
}

// ---------- Einstellungen ----------
async function einstellungenLaden() {
  E = await versuch(() => api('einstellungen')); if (!E || !Z) return;
  $('#es-wartezeit').value = E.wartezeit; $('#es-neustart').value = E.neustart_fenster; $('#es-spaet').value = E.spaet_max;
  $('#es-obs-an').checked = E.obs.an; $('#es-leiste').checked = E.fenster.in_leiste; $('#es-updates').checked = E.updates.pruefen;
  $('#es-autostart').checked = Z.autostart; $('#es-autostart').disabled = !Z.autostart_moeglich;
  $('#es-verknuepfung').disabled = !Z.verknuepfung_moeglich;
  $('#es-info').textContent = `Version ${Z.version} · Daten: ${Z.daten}${Z.portabel ? ' (portable Version)' : ''}` + (Z.tray ? '' : ' · Symbol neben der Uhr nicht verfügbar (pystray fehlt)');
}
$('#es-speichern').addEventListener('click', () => versuch(async () => {
  E = await api('einstellungen_speichern', { wartezeit: $('#es-wartezeit').value, neustart_fenster: $('#es-neustart').value, spaet_max: $('#es-spaet').value,
    obs: { an: $('#es-obs-an').checked }, fenster: { in_leiste: $('#es-leiste').checked }, updates: { pruefen: $('#es-updates').checked } });
  if (Z.autostart_moeglich && $('#es-autostart').checked !== Z.autostart) await api('autostart_setzen', $('#es-autostart').checked);
  meldung('#es-meldung', 'Gespeichert', 'ok'); zustandLaden();
}, '#es-meldung'));
$('#es-verknuepfung').addEventListener('click', () => versuch(async () => {
  meldung('#es-vk-meldung', 'lege an …'); await api('verknuepfung_erstellen'); meldung('#es-vk-meldung', 'Auf dem Desktop angelegt', 'ok');
}, '#es-vk-meldung'));
$('#es-ordner').addEventListener('click', () => versuch(() => api('ordner_oeffnen', 'daten')));
$('#es-daten-loeschen').addEventListener('click', async () => {
  if (!await frage('Verlauf und Protokoll löschen?', el('p', {}, 'Der Verlauf und alle Protokoll-Dateien werden sofort gelöscht. Einstellungen und Zugänge bleiben.'), 'Löschen')) return;
  await versuch(async () => { await api('verlauf_protokoll_loeschen'); leeren($('#pr-inhalt')); $('#es-daten-meldung').textContent = 'Gelöscht.'; });
});

// ---------- Versionen und Updates ----------
let vsTimer = null;
const UPDATE_ART = { installiert: 'installierte Version', portabel: 'portable Version', quelle: 'Python-Fassung' };
async function versionenOeffnen(daten) {
  const v = daten || await versuch(() => api('versionen')); if (!v) return;
  const neu = new Set(v.neu || []);
  $('#vs-neu-hinweis').hidden = !neu.size;
  $('#vs-neu-hinweis').textContent = neu.size ? `Die App wurde auf Version ${v.version} aktualisiert. Das ist neu:` : '';
  leeren($('#vs-liste'), v.eintraege.length ? v.eintraege.map((e, i) => {
    const d = el('details', { klasse: neu.has(e.version) ? 'neu' : '' }, el('summary', {}, 'Version ' + e.version, el('span', { klasse: 'gedimmt', text: e.datum })),
      el('ul', {}, e.punkte.map(x => el('li', {}, x))));
    d.open = neu.size ? neu.has(e.version) : i === 0; return d;
  }) : el('p', { klasse: 'gedimmt', text: 'Kein Versionsverlauf gefunden.' }));
  updateZeichnen(v.update);
  $('#versionen').hidden = false; $('#vs-schliessen').focus();
}
function versionenSchliessen() { $('#versionen').hidden = true; clearInterval(vsTimer); vsTimer = null; }
function updateZeichnen(u) {
  if (!u) return;
  const teile = [el('p', {}, el('b', {}, `Installiert: Version ${u.version}`), ` (${UPDATE_ART[u.art] || u.art})`)];
  const zeit = u.zeit ? ` Zuletzt gesucht: ${u.zeit}.` : '';
  const knoepfe = [el('button', { klasse: 'knopf knopf-rand klein', id: 'vs-pruefen', onclick: updatePruefen }, 'Jetzt suchen')];
  if (u.status === 'neu') {
    teile.push(el('p', { klasse: 'ergebnis warn' }, `Neue Version ${u.neu} verfügbar.`));
    if (u.notizen) teile.push(el('div', { klasse: 'vs-notizen', text: u.notizen }));
    if (u.installieren) knoepfe.unshift(el('button', { klasse: 'knopf knopf-rot klein', id: 'vs-installieren', onclick: updateInstallieren }, 'Herunterladen und installieren'));
    knoepfe.push(el('button', { klasse: u.installieren ? 'knopf-text' : 'knopf knopf-rot klein', id: 'vs-seite', onclick: () => versuch(() => api('update_seite_oeffnen')) }, 'Zur Download-Seite'));
    if (!u.installieren) teile.push(el('p', { klasse: 'gedimmt klein', text: u.art === 'portabel'
      ? 'Portable Version: ZIP von der Download-Seite laden und über den alten Ordner entpacken – der Ordner „daten“ bleibt.'
      : u.art === 'quelle' ? 'Python-Fassung: neue Dateien von der Download-Seite bzw. aus GitHub holen.' : 'Für diese Version liegt kein Installer bereit – bitte die Download-Seite öffnen.' }));
  } else if (u.status === 'aktuell') standZeile(teile, 'Das ist die neueste Version.' + zeit, 'ok');
  else if (u.status === 'keine') standZeile(teile, 'Auf GitHub ist noch keine Version veröffentlicht.' + zeit, '');
  else if (u.status === 'fehler') standZeile(teile, `Suche ging nicht: ${u.fehler}` + zeit, 'fehler');
  else standZeile(teile, u.an ? 'Noch nicht gesucht – das passiert kurz nach dem Start und dann einmal täglich.' : 'Noch nicht gesucht.', '');
  if (!u.an) teile.push(el('p', { klasse: 'gedimmt klein', text: 'Die tägliche Suche ist aus (Einstellungen → Programm).' }));
  const l = u.laden || {};
  if (l.status) teile.push(el('p', { klasse: 'ergebnis ' + (l.status === 'fehler' ? 'fehler' : l.status === 'startet' ? 'ok' : ''), id: 'vs-laden' },
    l.text + (l.status === 'laedt' && l.prozent != null ? ` (${l.prozent} %)` : '')));
  const laeuft = l.status === 'laedt' || l.status === 'startet';
  for (const k of knoepfe) if (k.tagName === 'BUTTON' && k.id !== 'vs-seite') k.disabled = laeuft;
  teile.push(el('div', { klasse: 'knopfreihe' }, knoepfe));
  leeren($('#vs-update'), teile);
  if (laeuft && !vsTimer) vsTimer = setInterval(async () => {
    const s = await versuch(() => api('update_status')); if (!s) return;
    updateZeichnen(s); if (!(s.laden.status === 'laedt' || s.laden.status === 'startet')) { clearInterval(vsTimer); vsTimer = null; }
  }, 500);
}
function standZeile(teile, text, art) { teile.push(el('p', { klasse: 'ergebnis ' + art, id: 'vs-stand', text })); }
async function updatePruefen() {
  const b = $('#vs-pruefen'); if (b) { b.disabled = true; b.textContent = 'Suche …'; }
  const u = await versuch(() => api('update_pruefen')); if (u) { updateZeichnen(u); zustandLaden(); } else if (b) { b.disabled = false; b.textContent = 'Jetzt suchen'; }
}
async function updateInstallieren() {
  if (!await frage('Update installieren?', [el('p', {}, 'Die App lädt den Installer von GitHub, prüft seine Prüfsumme, startet ihn und beendet sich. Der Installer startet die App am Ende wieder.'),
    el('p', { klasse: 'gedimmt klein' }, 'Windows fragt eventuell nach Administratorrechten oder warnt, weil das Programm noch nicht signiert ist. Während eines Streams geht das Update nicht.')], 'Installieren')) return;
  try { updateZeichnen(await api('update_installieren')); }
  catch (e) {
    const s = await versuch(() => api('update_status')); if (s) updateZeichnen(s);
    $('#vs-update').insertBefore(el('p', { klasse: 'ergebnis fehler', id: 'vs-fehler', text: e.message }), $('#vs-update .knopfreihe'));
  }
}
$('#kopf-version').addEventListener('click', () => versionenOeffnen());
$('#es-versionen').addEventListener('click', () => versionenOeffnen());
$('#vs-x').addEventListener('click', versionenSchliessen);
$('#vs-schliessen').addEventListener('click', versionenSchliessen);
$('#versionen').addEventListener('click', e => { if (e.target.id === 'versionen') versionenSchliessen(); });

// ---------- Start ----------
(async () => {
  await bereit; await zustandLaden(); await einrichtungFuellen(true); await protokollHolen();
  if (Z && Object.values(Z.plattformen).every(x => !x.zugang) && !Z.obs_geprueft) zeigeSeite('einrichtung');
  setInterval(zustandLaden, 2000); setInterval(protokollHolen, 1000);
  const v = await versuch(() => api('versionen')); if (v && v.neu && v.neu.length) versionenOeffnen(v);   // einmal nach einem Update
})();
