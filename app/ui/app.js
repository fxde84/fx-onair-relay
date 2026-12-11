/* FX OnAir Relay – Oberfläche. Spricht mit Python über pywebview (eigenes Fenster) oder HTTP (Browser-Modus). */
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
  if (!$('#assistent').hidden && $('#dialog').hidden) return;   // 0.15.0: Esc schließt den Assistenten bewusst nicht
  if (!$('#dialog').hidden) $('#dl-nein').click(); else if (!$('#versionen').hidden) versionenSchliessen();
  else if (!$('#tf-zoom').hidden) $('#tf-zoom').hidden = true;
  else if (!$('#ei-lightbox').hidden) lbZu();
});
async function versuch(f, sel) { try { return await f(); } catch (e) { if (sel) meldung(sel, e.message, 'fehler'); else protokollZeile({ t: e.message, a: 'fehler', z: new Date().toTimeString().slice(0, 8) }); return undefined; } }
// Vorschau-Text sicher als Knoten (nie innerHTML): Links; bei Discord (mitFormat) auch fett, kursiv, unterstrichen, durchgestrichen, Spoiler und Zitat
const FORMAT_RE = /(https?:\/\/\S+)|\*\*([^*\n]+)\*\*|__([^_\n]+)__|~~([^~\n]+)~~|\|\|([^|\n]+)\|\||\*([^*\n]+)\*/g;
function zeileMitFormat(text, mitFormat) {
  const teile = []; let pos = 0, m; FORMAT_RE.lastIndex = 0;
  while ((m = FORMAT_RE.exec(text))) {
    if (m.index > pos) teile.push(text.slice(pos, m.index));
    if (m[1]) teile.push(el('a', { href: '#', title: m[1] }, m[1]));
    else if (!mitFormat) teile.push(m[0]);
    else if (m[2]) teile.push(el('b', {}, m[2]));
    else if (m[3]) teile.push(el('u', {}, m[3]));
    else if (m[4]) teile.push(el('s', {}, m[4]));
    else if (m[5]) teile.push(el('span', { klasse: 'spoiler', title: 'Spoiler – Klick zeigt ihn', onclick: e => e.currentTarget.classList.toggle('offen') }, m[5]));
    else teile.push(el('i', {}, m[6]));
    pos = m.index + m[0].length;
  }
  if (pos < text.length) teile.push(text.slice(pos));
  return teile;
}
function textMitLinks(text, mitFormat) {
  if (!mitFormat) return zeileMitFormat(text, false);
  const teile = [], zeilen = text.split('\n'); let zitat = null;
  zeilen.forEach((z, i) => {
    const istZitat = z.startsWith('> ') || z === '>';
    if (istZitat) { if (!zitat) { zitat = el('blockquote', {}); teile.push(zitat); } else zitat.append('\n'); zitat.append(...zeileMitFormat(z.replace(/^> ?/, ''), true)); return; }
    zitat = null; teile.push(...zeileMitFormat(z, true)); if (i < zeilen.length - 1 && !(zeilen[i + 1].startsWith('> ') || zeilen[i + 1] === '>')) teile.push('\n');
  });
  return teile;
}

// ---------- Navigation ----------
let seite = 'uebersicht';
function zeigeSeite(s) {
  seite = s;
  $$('.nav-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.seite === s));
  $$('.seite').forEach(x => x.hidden = x.id !== 's-' + s);
  if (s === 'protokoll') { prReiter('protokoll'); prGesehen = prLetzte; prZahl(); }
  if (s === 'einstellungen') einstellungenLaden();
  if (s === 'vorlagen') vorlagenLaden();
  if (s === 'einrichtung') einrichtungFuellen(true);
  $('.haupt').classList.toggle('haupt-ei', s === 'einrichtung');
  bandZeigen();
}
$$('.nav-knopf').forEach(k => k.addEventListener('click', () => zeigeSeite(k.dataset.seite)));
// 0.13.0: Navigation oben (im Kopf) oder seitlich (Seitenleiste, einklappbar auf Symbole). Gleiche Knöpfe, sie wandern nur.
$$('.nav-knopf').forEach(k => { if (!k.querySelector('svg.symbol')) { const sy = symbol(k.dataset.seite); if (sy) k.prepend(sy); } k.title = k.querySelector('.nav-name').textContent; });
// 0.14.0: Erscheinungsbild hell/dunkel. „system“ folgt Windows (auch während die App läuft); setzt <html data-modus>.
const HELL_MQ = matchMedia('(prefers-color-scheme: light)'); let THEMA = 'system';
function themaSetzen(f) {
  THEMA = (f && f.thema) || 'system';
  document.documentElement.dataset.modus = THEMA === 'system' ? (HELL_MQ.matches ? 'hell' : 'dunkel') : THEMA;
}
HELL_MQ.addEventListener('change', () => { if (THEMA === 'system') themaSetzen({ thema: 'system' }); });
// 0.16.0: Seitennavigation ohne Kopfband – Logo, Navigation, Live-Zustand und Version stehen dann in der Seitenleiste
function navigationSetzen(f) {
  const seite = f && f.navigation === 'seite', kopf = $('header.kopf'), leiste = $('#seitenleiste'), unten = $('#seite-unten');
  const marke = $('.marke'), nav = $('.nav'), version = $('#kopf-version'), live = $('#live-marke');
  if (seite && nav.parentElement !== leiste) { leiste.prepend(marke, nav); unten.prepend(live, version); }
  if (!seite && nav.parentElement === leiste) kopf.append(marke, nav, version, live);
  kopf.hidden = seite; document.body.classList.toggle('nav-seite', seite);
  leiste.hidden = !seite; const zu = seite && !!f.seite_zu; leiste.classList.toggle('zu', zu);
  const kn = $('#seite-klappen'); leeren(kn, symbol(zu ? 'rechts' : 'links'));
  kn.title = zu ? 'Navigation aufklappen' : 'Navigation einklappen'; kn.setAttribute('aria-label', kn.title); kn.setAttribute('aria-expanded', zu ? 'false' : 'true');
}
$('#seite-klappen').addEventListener('click', () => versuch(async () => {
  E = await api('einstellungen_speichern', { fenster: { seite_zu: !$('#seitenleiste').classList.contains('zu') } }); navigationSetzen(E.fenster);
}));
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
  Z = z; uebersicht(); einrichtungFuellen(false); vorlagenArten(); tfZustandGeaendert();
}
// Großer Statusbereich oben in der Übersicht: was gerade los ist, in einem Satz
const LIVE_STATUS = ['wartet', 'postet', 'gepostet', 'teilweise', 'fehler', 'nichts', 'zu_spaet', 'abgebrochen'];
function statusKopf(Z) {
  const s = Z.sitzung, live = !!s && s.ende == null && LIVE_STATUS.includes(s.status);
  if (live && s.status === 'wartet') return { art: 'wartet', titel: 'Live erkannt', unter: `Post in ${s.wartet_noch} s` };
  if (live) {
    const teile = [s.titel, s.spiel].filter(Boolean);
    if (typeof s.start === 'number') {
      const m = Math.max(0, Math.floor((Date.now() / 1000 - s.start) / 60));
      teile.push(m < 1 ? 'seit weniger als einer Minute' : m < 60 ? `seit ${m} Min.` : `seit ${Math.floor(m / 60)} Std. ${m % 60} Min.`);
    }
    return { art: 'live', titel: 'Du bist live', unter: teile.join(' · ') };
  }
  const erkennt = (Z.obs || {}).verbunden || ['twitch', 'youtube', 'kick'].some(q => Z[q] && Z[q].verbunden);
  return erkennt ? { art: 'bereit', titel: 'Bereit', unter: 'Die App wartet auf deinen Live-Start' }
    : { art: 'getrennt', titel: 'Keine Live-Erkennung', unter: (Z.obs || {}).text === 'nicht eingerichtet' || progOffen(Z) ? 'Noch keine Live-Erkennung eingerichtet' : `${progKurz(Z)} ist nicht verbunden` };
}
// 0.20.0 (Wunsch 40): Hinweisband der Übersicht – nur Live-Erkennung; eine eingerichtete, eingeschaltete Quelle,
// die seit mindestens 30 s nicht verbunden ist (seit = {quelle: ms}, jetzt in ms). Reine Funktion, kein DOM.
const BAND_FRIST = 30000;
function bandRelevant(Z, E) {
  const o = Z.obs || {}, q = x => !!(x.an && x.erkennung && !x.verbunden), tw = Z.twitch || {}, yt = Z.youtube || {}, kk = Z.kick || {};
  return { programm: !!(E && E.obs && E.obs.an && o.text !== 'nicht eingerichtet' && !o.verbunden) && !progOffen(Z),   // 0.21.3: offen → kein Band
    twitch: !!tw.angemeldet && q(tw), youtube: !!yt.angemeldet && q(yt), kick: !!kk.eingerichtet && q(kk) };
}
// 0.21.0 (Wunsch 41): ein dauerhafter Fehler (Passwort/Token falsch, Anmeldung abgelaufen) kommt sofort, „gerade nicht verbunden“ erst nach 30 s
function bandEintraege(Z, E, seit, jetzt) {
  const r = bandRelevant(Z, E), lang = (q, dauerhaft) => r[q] && (!!dauerhaft || (!!seit && seit[q] != null && jetzt - seit[q] >= BAND_FRIST));
  const satz = t => /[.!?…]$/.test(t) ? t : t + '.', raus = [], o = Z.obs || {}, pk = progKurz(Z);
  if (lang('programm', o.dauerhaft)) raus.push(o.dauerhaft ? { quelle: 'programm', text: satz(`${pk}: ${o.text || 'Verbindung nicht möglich'}`), karte: 'obs' }
    : { quelle: 'programm', text: `${pk} ist nicht verbunden. Starte ${pk} – die App verbindet sich von selbst.`, karte: null });
  for (const q of ['twitch', 'youtube', 'kick']) {
    const x = Z[q] || {};
    if (lang(q, x.dauerhaft)) raus.push({ quelle: q, text: satz(`${NAMEN[q]}: Live-Erkennung gerade nicht möglich – ${x.text || 'keine Verbindung'}`), karte: x.dauerhaft ? q : null });
  }
  return raus;
}
// Seit wann eine Quelle nicht verbunden ist (gilt auch nach einem Verbindungsverlust); verbunden oder nicht relevant → gelöscht
const bandSeit = {};
// 0.21.0 (Wunsch 41): ein Band für Übersicht, Einrichtung und Vorlagen – es wandert beim Seitenwechsel in den Platz der Seite (.band-platz);
// so gibt es nur ein role="status" und nichts wird beim Wechsel doppelt vorgelesen. Protokoll und Einstellungen zeigen es nicht.
const BAND_SEITEN = ['uebersicht', 'einrichtung', 'vorlagen'];
function bandZeigen() {
  if (!Z) return;
  const jetzt = Date.now(), platz = $(`.band-platz[data-band="${seite}"]`);
  if (platz && $('#ue-band').parentElement !== platz) platz.append($('#ue-band'));
  for (const [q, an] of Object.entries(bandRelevant(Z, E))) { if (an) { if (bandSeit[q] == null) bandSeit[q] = jetzt; } else delete bandSeit[q]; }
  const be = bandEintraege(Z, E, bandSeit, jetzt), b = $('#ue-band'), sig = JSON.stringify(be);
  b.hidden = !be.length || !BAND_SEITEN.includes(seite); if (b.dataset.sig === sig) return; b.dataset.sig = sig;
  leeren(b, be.map(x => el('div', { klasse: 'ue-band-zeile', 'data-quelle': x.quelle }, symbol(x.quelle === 'programm' ? 'obs' : x.quelle), el('span', {}, x.text),
    x.karte ? el('button', { klasse: 'knopf knopf-rand klein', onclick: () => { zeigeSeite('einrichtung'); karteOeffnen(x.karte); } }, 'Karte öffnen') : null)));
}
function progKurz(Z) { return ((Z && Z.programm) || {}).kurz || 'OBS'; }   // 0.17.0: gewähltes Streaming-Programm
// 0.21.3 (Programm-Wahl): „Weiß ich nicht“ und nichts eingerichtet → Z.programm.wahl === 'offen'. Für die Anzeige nie „OBS“ vorgeben.
function progOffen(Z) { return ((Z && Z.programm) || {}).wahl === 'offen'; }
function progAnzeige(Z) { return progOffen(Z) ? 'Programm' : progKurz(Z); }
const KOPF_ZEICHEN = { bereit: 'haken', getrennt: 'getrennt', wartet: 'uhr', live: 'obs' };
function uebersicht() {
  const o = Z.obs || {};
  const sk = statusKopf(Z), sb = $('#ue-statusbereich');
  if (sb.dataset.art !== sk.art || !$('#ue-status-zeichen').firstChild) leeren($('#ue-status-zeichen'), symbol(KOPF_ZEICHEN[sk.art]));
  sb.dataset.art = sk.art; $('#ue-status-titel').textContent = sk.titel; $('#ue-status-unter').textContent = sk.unter;
  const pOffen = progOffen(Z), obsOffen = o.text === 'nicht eingerichtet' || pOffen;   // 0.16.1: grau wie bei Twitch, kein „neu verbinden“; 0.21.3: auch ohne Wahl
  const oText = pOffen ? 'noch nicht gewählt' : o.text || '…';
  $('#ue-obs-punkt').className = 'punkt ' + (o.verbunden ? 'ok' : obsOffen ? '' : o.dauerhaft ? 'fehler' : 'warn');
  $('#ue-obs-text').textContent = oText; $('#ue-obs-zeile').title = progAnzeige(Z) + ': ' + oText; $('#ue-obs-neu').hidden = !!o.verbunden || obsOffen;
  $('#ue-obs-zeile b').textContent = progAnzeige(Z); $('#ue-obs-neu').textContent = progKurz(Z) + ' neu verbinden';
  // 0.12.0: alle Verbindungen – Quellen und Post-Plattformen, die in den Einstiegsfragen gewählt (oder schon eingerichtet) sind
  const zeigQ = (Z.anzeigen || {}).quellen || ['obs', 'twitch', 'youtube', 'kick'], zeigP = (Z.anzeigen || {}).plattformen || Object.keys(Z.plattformen);
  $('#ue-obs-zeile').hidden = !zeigQ.includes('obs');
  const tw = Z.twitch || {};
  $('#ue-twitch-zeile').hidden = !zeigQ.includes('twitch');
  $('#ue-twitch-punkt').className = 'punkt ' + (!tw.angemeldet ? '' : tw.verbunden ? 'ok' : !tw.an || !tw.erkennung ? '' : tw.dauerhaft ? 'fehler' : 'warn');
  $('#ue-twitch-text').textContent = !tw.angemeldet ? 'nicht eingerichtet' : !tw.an ? 'aus' : !tw.erkennung ? 'nur Titel/Kategorie' : (tw.text || '…'); $('#ue-twitch-zeile').title = 'Twitch: ' + $('#ue-twitch-text').textContent;
  const yt = Z.youtube || {}, kk = Z.kick || {};
  for (const [q, x, da, titel] of [['youtube', yt, yt.angemeldet, yt.titel], ['kick', kk, kk.eingerichtet, kk.titel_spiel]]) {
    $(`#ue-${q}-zeile`).hidden = !zeigQ.includes(q);
    $(`#ue-${q}-punkt`).className = 'punkt ' + (!da ? '' : x.verbunden ? 'ok' : !x.an || !x.erkennung ? '' : x.dauerhaft ? 'fehler' : 'warn');
    $(`#ue-${q}-text`).textContent = !da ? 'nicht eingerichtet' : !x.an ? 'aus' : !x.erkennung ? (titel ? 'nur Titel' : 'Erkennung aus') : (x.text || 'startet …');
    $(`#ue-${q}-zeile`).title = NAMEN[q] + ': ' + $(`#ue-${q}-text`).textContent;
  }
  bandZeigen();
  $('#ue-pf-trenner').hidden = !zeigP.length;
  $('#ue-statusbereich .sb-label').hidden = !zeigQ.length;   // „Live-Erkennung“ nur mit mindestens einer Quelle
  leeren($('#ue-pf-pillen'), zeigP.map(p => { const x = Z.plattformen[p], [t, k] = pilleZustand(x);
    return el('span', { klasse: 'status-pille', 'data-pille': p, title: `${x.name}: ${t}` }, el('span', { klasse: 'punkt ' + k }), el('b', {}, x.name), el('span', { klasse: 'sp-text' }, t)); }));
  const liefern = [tw.angemeldet && tw.an && tw.titel_spiel && 'Twitch', yt.angemeldet && yt.an && yt.titel && 'YouTube', kk.eingerichtet && kk.an && kk.titel_spiel && 'Kick'].filter(Boolean);
  $('#ns-hinweis').textContent = liefern.length
    ? `Titel und Kategorie kommen beim Posten von ${liefern.join(' / ')}. Die Felder hier gelten nur, wenn dort nichts geliefert wird.`
    : 'Wird nur benutzt, wenn Twitch, YouTube oder Kick keinen Titel liefern. Füllt die Platzhalter {titel} und {spiel}.';
  const s = Z.sitzung, live = s && s.ende == null && LIVE_STATUS.includes(s.status);
  $('#kopf-version-text').textContent = 'v' + Z.version;
  $('#kopf-testprofil').hidden = !Z.testprofil;
  document.title = 'FX OnAir Relay' + (Z.testprofil ? ' – Testprofil' : '');
  $('#kopf-update').hidden = !(Z.update && Z.update.status === 'neu');
  $('#kopf-version').title = Z.update && Z.update.status === 'neu' ? `Neue Version ${Z.update.neu} verfügbar – Klick für Details` : 'Versionen und Updates';
  const lm = $('#live-marke');
  lm.className = 'live-marke' + (live ? (s.status === 'wartet' ? ' wartet' : ' live') : '');
  const erkennt = o.verbunden || [tw, yt, kk].some(x => x.verbunden);
  lm.textContent = live ? (s.status === 'wartet' ? `live · post in ${s.wartet_noch} s` : 'LIVE') : (erkennt ? 'nicht live' : o.text === 'nicht eingerichtet' || progOffen(Z) ? 'keine Live-Erkennung' : progKurz(Z) + ' nicht verbunden');   // 0.16.1
  lm.title = 'Live-Erkennung: ' + lm.textContent;
  const box = $('#ue-sitzung');
  box.classList.toggle('vorbei', !live); box.hidden = !live;   // Sitzung nur zeigen, solange der Stream läuft (Bereit = kompakt)
  if (!s) leeren(box, el('p', { klasse: 'gedimmt klein' }, 'Noch kein Stream erkannt.'));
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
  const pl = $('#ue-plattformen'); leeren(pl, zeigP.length ? Object.entries(Z.plattformen).filter(([p]) => zeigP.includes(p)).map(([p, x]) => plattformZeile(p, x))
    : el('p', { klasse: 'gedimmt', id: 'ue-keine-plattform' }, 'Noch keine Plattform gewählt – ', el('a', { href: '#', onclick: e => { e.preventDefault(); zeigeSeite('einrichtung'); } }, 'Einrichtung öffnen'), '.'));
  videosZeigen();
}
function pilleZustand(x) {
  return x.bereit ? ['bereit', 'ok'] : !x.zugang ? ['nicht eingerichtet', ''] : !x.geprueft ? ['nicht getestet', 'warn'] : x.pause ? ['pausiert', 'warn']
    : x.an ? [x.grund || 'nicht bereit', 'warn'] : ['aus', ''];
}
const ARTNAME = { live: 'Live-Start', video: 'Neues Video', short: 'Neuer Short', premiere: 'Premiere' };
const ARTWANN = { video: 'bei jedem neuen Video', short: 'bei jedem neuen Short', premiere: 'bei jeder Premiere, sobald sie startet' };
function videosZeigen() {
  const v = Z.videos || {}, karte = $('#ue-videos'); karte.hidden = !v.an; if (!v.an) return;
  const t = $('#ue-videos-text'); t.textContent = v.text || '…'; t.className = 'zustand ' + (v.verbunden ? 'ok' : v.dauerhaft ? 'fehler' : 'warn');
  const offen = Object.values(Z.meldungen || {}).every(m => !Object.values(m).some(x => x.an));
  leeren($('#ue-videos-liste'), offen ? el('p', { klasse: 'zustand warn klein' }, 'Noch keine Plattform für Videos, Shorts oder Premieren eingeschaltet – siehe Einrichtung → Karte „Einschalten“.') : null,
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
// Eine Zeile je Plattform (Übersicht und Einrichtung → „Einschalten“): Symbol, Name, Zustand, Schalter Pause und An
function plattformZeile(p, x) {
  const darf = x.zugang && x.geprueft;
  const zust = x.bereit ? ['bereit – postet beim nächsten Live-Start', 'ok'] : !x.zugang ? ['kein Zugang – siehe Einrichtung', 'warn'] : !x.geprueft ? ['Zugang noch nicht getestet', 'warn']
    : x.pause ? ['pausiert – sendet nichts', 'warn'] : x.an ? [x.grund || 'nicht bereit', 'warn'] : ['ausgeschaltet', ''];
  return el('div', { klasse: 'pf-zeile', 'data-plattform': p, title: x.geprueft ? `Getestet: ${x.geprueft.zeit} · ${x.geprueft.info}` : '' },
    symbol(p) || el('span'),
    el('div', { klasse: 'pf-name' }, el('b', {}, x.name), el('span', { klasse: 'zustand ' + zust[1], 'data-zustand': p }, zust[0])),
    el('label', { klasse: 'schalter' }, el('input', { type: 'checkbox', klasse: 'pause', 'data-pause': p, checked: x.pause, onchange: e => pausieren(p, e.target) }), 'Pause'),
    el('label', { klasse: 'schalter', title: darf ? 'Beim Live-Start posten' : 'Erst Zugang eintragen und testen' },
      el('input', { type: 'checkbox', 'data-an': p, checked: x.an, disabled: !darf && !x.an, 'aria-label': `${x.name}: beim Live-Start posten`, onchange: e => schalten(p, e.target) }), 'An'));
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
// ----- Karte „Programm verbinden“ (0.17.0): OBS, PRISM, Streamlabs, Meld, vMix -----
const PROG_OHNE_SCHNITTSTELLE = { xsplit: 'XSplit', browser: 'Browser', konsole: 'Konsole', handy: 'Handy oder Tablet', anderes: 'anderes Programm' };
function geheimName() { return ((Z && Z.programm) || {}).geheim === 'token' ? 'Token' : 'Passwort'; }
// 0.21.3: ohne Wahl zuerst „Womit gehst du live?“ – die fünf Programme und „Nur über Kanal“; die Felder erst danach.
// Bei jeder Zustandsänderung (nicht nur beim Füllen der Felder), damit z. B. die Antwort im Assistenten sofort wirkt.
function programmWahlZeigen() { const offen = progOffen(Z); $('#ei-programm-wahl').hidden = !offen; $('#ei-programm-felder').hidden = offen; }
function programmKarte() {
  const pr = Z && Z.programm; if (!pr) return;
  programmWahlZeigen();
  const wsig = pr.liste.map(([id]) => id).join();
  if ($('#ei-programm-wahl-knoepfe').dataset.sig !== wsig) { $('#ei-programm-wahl-knoepfe').dataset.sig = wsig;
    leeren($('#ei-programm-wahl-knoepfe'), pr.liste.map(([id, name]) => el('button', { klasse: 'knopf knopf-rand', 'data-wahl': id }, name)),
      el('button', { klasse: 'knopf knopf-rand', 'data-wahl': 'kanal' }, 'Nur über Kanal')); }
  const sel = $('#ei-programm');
  leeren(sel, pr.liste.map(([id, name]) => el('option', { value: id, selected: id === pr.art }, name)));
  $$('#ei-schritte [data-schritt="obs"] ol[data-programm], #ei-lb-inhalt [data-schritt="obs"] ol[data-programm]').forEach(o => { o.hidden = o.dataset.programm !== pr.art; });
  $('#ei-obs-host').value = pr.host; $('#ei-obs-port').value = pr.port;
  $('#ei-obs-geheim-feld').hidden = !pr.geheim; $('#ei-obs-loeschen').hidden = !pr.geheim;
  $('#ei-obs-geheim-name').textContent = pr.geheim === 'token' ? 'API-Token' : 'Server-Passwort';
  $('#ei-obs-loeschen').textContent = geheimName() + ' löschen';
  const antwort = TS && TS.antworten ? TS.antworten.programm : '', h = $('#ei-programm-hinweis'); let text = '';
  if (PROG_OHNE_SCHNITTSTELLE[antwort] && pr.gewaehlt === '')
    text = `Dein Programm (${PROG_OHNE_SCHNITTSTELLE[antwort]}) meldet den Start nicht direkt. Die App erkennt ihn über Twitch, YouTube oder Kick. Nutzt du doch eins der Programme oben, wähle es hier aus.`;
  else if (!pr.geheim) text = `${pr.name} hat kein Passwort – jedes Programm auf diesem PC kann es steuern. Die App liest nur, ob du live bist, und startet oder stoppt nie etwas.`;
  h.textContent = text; h.hidden = !text;
}
$('#ei-programm-wahl-knoepfe').addEventListener('click', e => { const k = e.target.closest('[data-wahl]'); if (!k) return;
  e.stopPropagation(); e.preventDefault();
  speichernMitFehler('obs', async () => {
    TS = await api('programm_waehlen', k.dataset.wahl); await zustandLaden(); tfZeichnen(); kartenZeigen(); programmKarte();
    if (k.dataset.wahl === 'kanal') lbZu(); else { $('#ei-obs-ergebnis').textContent = ''; const f = $('#ei-obs-host'); if (f) f.focus(); }
  });
});
$('#ei-programm').addEventListener('change', () => speichernMitFehler('obs', async () => {
  await api('einstellungen_speichern', { programm: { art: $('#ei-programm').value } });
  $('#ei-obs-ergebnis').textContent = ''; await zustandLaden(); programmKarte();
}));

// Nächster Stream
$('#ns-speichern').addEventListener('click', () => versuch(async () => {
  E = await api('einstellungen_speichern', { stream: { titel: $('#ns-titel').value, spiel: $('#ns-spiel').value } }); meldung('#ns-meldung', 'Gespeichert', 'ok');
}, '#ns-meldung'));

// Trockenlauf
$('#trocken-knopf').addEventListener('click', () => versuch(async () => {
  const art = $('#trocken-art').value, r = await api('trockenlauf', art);
  const pl = voPlattformen(); r.plattformen = r.plattformen.filter(x => pl.includes(x.plattform));   // 0.21.1: nur gewählte Plattformen
  const bilder = {};   // eigene Bilder (nur Live-Start); bei Videos kennt die App das Vorschaubild erst beim Posten → Beispielbild
  if (art === 'live') await Promise.all(r.plattformen.filter(x => x.bild).map(async x => { try { bilder[x.plattform] = await api('bild', x.plattform); } catch (e) { /* ohne Bild zeigen */ } }));
  leeren($('#trocken-ergebnis'), el('div', { klasse: 'trocken' }, r.plattformen.map(x => el('div', { klasse: 'trocken-eintrag', 'data-trocken': x.plattform },
    el('div', { klasse: 'trocken-kopf' }, symbol(x.plattform), el('b', {}, x.name), el('span', { klasse: 'zustand ' + (x.bereit ? 'ok' : 'warn') }, x.bereit ? 'würde posten' : 'würde nicht posten – ' + x.grund)),
    postAnsicht(x.plattform, { text: x.text, ping: x.ping, karte: x.karte, nachricht: x.nachricht, art, bildUrl: bilder[x.plattform] || null,
      beispielbild: art !== 'live' && !!x.beispielbild, ohneBildWarn: art === 'live' }),
    x.varianten > 1 ? el('p', { klasse: 'gedimmt klein trocken-varianten' }, `+ ${x.varianten - 1} weitere Variante${x.varianten > 2 ? 'n' : ''}, beim Posten zufällig`) : null,
    x.hinweise.map(h => el('div', { klasse: 'zustand warn klein' }, '⚠ ' + h)))),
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
    programmKarte(); $('#ei-kanal').value = E.stream.kanal;
    $('#ns-titel').value = E.stream.titel; $('#ns-spiel').value = E.stream.spiel;
  }
  kanalZeilen(felder);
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
  if (Z.obs_passwort && !Z.obs_geprueft) stand.obs = [geheimName() + ' vorhanden – bitte testen', 'warn'];
  if (progOffen(Z) && !Z.obs_geprueft && !Z.obs_passwort) stand.obs = ['noch nicht gewählt', ''];   // 0.21.3
  const tw = Z.twitch || {};
  const weg = x => !!(x.an && x.erkennung && !x.verbunden && !x.dauerhaft);   // 0.21.0: gerade nicht verbunden → gelb wie beim Programm
  stand.twitch = tw.angemeldet ? (weg(tw) ? ['angemeldet, gerade nicht verbunden', 'warn'] : [tw.verbunden ? 'verbunden' : tw.an ? 'angemeldet' : 'angemeldet, aus', tw.dauerhaft ? 'fehler' : 'ok']) : ['nicht angemeldet', ''];
  $('#ei-twitch-an').disabled = !tw.angemeldet;
  const yt = Z.youtube || {}, kk = Z.kick || {};
  stand.youtube = yt.angemeldet ? (weg(yt) ? ['angemeldet, gerade nicht verbunden', 'warn'] : [yt.verbunden ? 'verbunden' : yt.an ? 'angemeldet' : 'angemeldet, aus', yt.dauerhaft ? 'fehler' : 'ok'])
    : yt.unvollstaendig ? ['Anmeldung nicht abgeschlossen – „Testen“', 'fehler'] : ['nicht angemeldet', ''];
  stand.kick = kk.geprueft ? (weg(kk) ? ['getestet, gerade nicht verbunden', 'warn'] : [kk.verbunden ? 'verbunden' : kk.an ? 'getestet ✔' : 'getestet, aus', kk.dauerhaft ? 'fehler' : 'ok']) : kk.eingerichtet ? ['gespeichert – bitte testen', 'warn'] : ['nicht eingerichtet', ''];
  $('#ei-youtube-an').disabled = !yt.angemeldet; $('#ei-kick-an').disabled = !kk.geprueft;
  const strOk = E && E.stream.kanal && Object.values(E.stream.links).some(Boolean);
  stand.stream = strOk ? ['ausgefüllt', 'ok'] : ['noch leer', 'warn'];
  for (const [k, [t, a]] of Object.entries(stand)) { const m = $(`#ei-${k}-stand`); m.textContent = t; m.className = 'marke-stand ' + a; }
  // Pflicht: eine Live-Erkennung (OBS – oder OBS aus und Twitch/YouTube/Kick an), mindestens eine getestete Plattform, Kanal.
  const einePlattform = Object.values(Z.plattformen).some(x => x.geprueft);
  const andereErkennung = E && !E.obs.an && [tw.angemeldet && tw.an && tw.erkennung, yt.angemeldet && yt.an && yt.erkennung, kk.geprueft && kk.an && kk.erkennung].some(Boolean);
  const sichtbar = k => !TS || TS.karten.includes(k);
  const postKarte = ['discord', 'x', 'meta'].find(sichtbar) || 'discord';
  // 0.20.0 (Wunsch 40): das Programm zählt als erledigt, sobald es einmal getestet ist – die gerade fehlende Verbindung meldet das Band in der Übersicht
  const offen = [!(Z.obs.verbunden || Z.obs_geprueft) && !andereErkennung && sichtbar('obs') && 'obs', !einePlattform && postKarte, stand.stream[1] !== 'ok' && 'stream'].filter(Boolean);
  const zahl = $('#ei-offen'); zahl.hidden = !offen.length; zahl.textContent = offen.length;
  const zeigP = (Z.anzeigen || {}).plattformen || Object.keys(Z.plattformen);   // 0.21.0 (Wunsch 43): nur gewählte oder eingerichtete Plattformen
  leeren($('#ei-schalter'), Object.entries(Z.plattformen).filter(([p]) => zeigP.includes(p)).map(([p, x]) => plattformZeile(p, x)));
  $('#ei-youtube-videos').disabled = !yt.angemeldet;
  discordZiele(); videoMatrix(); vorlagenArten(); programmWahlZeigen(); kartenZeigen();
}
// 0.21.0 (Wunsch 43): „Dein Kanal“ zeigt nur gewählte (oder eingerichtete) Quellen wie die Übersicht – und jede mit schon gespeichertem Link,
// damit z. B. {twitch} in einer Vorlage nicht ins Leere zeigt. Neu gezeichnet nur beim Füllen der Felder oder wenn sich die Auswahl ändert.
let kanalSig = '';
function kanalZeilen(felder) {
  if (!E) return;
  const zeigQ = (Z.anzeigen || {}).quellen || Object.keys(E.stream_plattformen);
  const liste = Object.entries(E.stream_plattformen).filter(([k]) => zeigQ.includes(k) || E.stream.links[k]), sig = liste.map(([k]) => k).join();
  if (!felder && sig === kanalSig && $('#ei-links').childElementCount) return; kanalSig = sig;
  const haupt = liste.some(([k]) => k === E.stream.hauptlink) ? E.stream.hauptlink : (liste[0] || [])[0];
  leeren($('#ei-links'), liste.map(([k, n]) => el('div', { klasse: 'plattform-zeile' },
    el('label', { klasse: 'haken' }, el('input', { type: 'checkbox', 'data-sp': k, checked: E.stream.plattformen.includes(k) }), n),
    el('input', { 'data-link': k, value: E.stream.links[k] || '', placeholder: `https://… (${n}-Kanal)`, 'aria-label': `Link ${n}` }),
    el('label', { klasse: 'haken klein', title: 'Dieser Link wird für {link} benutzt' }, el('input', { type: 'radio', name: 'hauptlink', value: k, checked: haupt === k }), 'für {link}'))));
}
// 0.21.0 (Wunsch 42): Video, Short und Premiere gibt es nur, wenn YouTube angemeldet und „Neue Videos, Shorts und Premieren melden“ an ist
function videosAn() { return !!(Z && (Z.videos || {}).an && (Z.youtube || {}).angemeldet); }
// 0.21.0 (Nachtrag zu Wunsch 43): Plattform-Reiter der Vorlagen nur für gewählte oder eingerichtete Post-Plattformen (wie die Übersicht);
// ist keine gewählt, bleiben alle vier.
const VO_PLATTFORMEN = ['discord', 'x', 'facebook', 'instagram'];
function voPlattformen() { const z = ((Z && Z.anzeigen) || {}).plattformen || VO_PLATTFORMEN, l = VO_PLATTFORMEN.filter(p => z.includes(p)); return l.length ? l : VO_PLATTFORMEN; }
function vorlagenArten(zeichnen = true) {
  const an = videosAn(), pl = voPlattformen();
  $$('#vo-arten .art-knopf').forEach(k => { if (k.dataset.art !== 'live') k.hidden = !an; });
  // 0.21.1: auch das Ereignis der Vorschau in der Übersicht
  $$('#trocken-art option').forEach(o => { if (o.value !== 'live') { o.hidden = o.disabled = !an; } });
  if (!an && $('#trocken-art').value !== 'live') $('#trocken-art').value = 'live';
  $$('#s-vorlagen .reiter-knopf').forEach(k => { k.hidden = !pl.includes(k.dataset.vorlage); });
  $('#vo-kopieren-knopf').hidden = pl.length < 2;
  const artWeg = !an && voArt !== 'live', pWeg = !pl.includes(voP);
  if (!artWeg && !pWeg) return;
  if (seite === 'vorlagen' && E && zeichnen && voUngespeichert()) return;   // nichts Ungespeichertes wegwerfen
  for (const s of Object.keys(voEntwurf)) delete voEntwurf[s];
  if (artWeg) voArt = 'live'; if (pWeg) voP = pl[0];
  if (seite === 'vorlagen' && E && zeichnen) vorlageZeigen(voP);
  else { $$('.art-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.art === voArt)); $$('#s-vorlagen .reiter-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.vorlage === voP)); }
}
function discordZiele() {
  const ziele = Z.discord_ziele || [], vid = videosAn(), fuer = z => z.fuer.filter(a => vid || a === 'live');
  leeren($('#ei-dz-liste'), ziele.map(z => el('div', { klasse: 'dz-zeile', 'data-ziel': z.id },
    el('b', {}, z.name),
    el('span', { klasse: 'zustand ' + (z.geprueft ? 'ok' : z.webhook ? 'warn' : 'fehler') }, z.geprueft ? 'getestet ✔' : z.webhook ? 'bitte testen' : 'kein Webhook'),
    el('span', { klasse: 'gedimmt klein' }, fuer(z).length ? 'für: ' + fuer(z).map(a => ARTNAME[a]).join(', ') : 'noch keiner Meldung zugeordnet'),
    z.id !== '1' ? el('button', { klasse: 'knopf-text', 'data-dz-testen': z.id, onclick: () => zielTesten(z) }, 'Testen') : null,
    el('button', { klasse: 'knopf-text', onclick: () => zielAendern(z) }, z.id === '1' ? 'Umbenennen' : 'Ändern'),
    z.id !== '1' ? el('button', { klasse: 'knopf-text', 'data-dz-loeschen': z.id, onclick: () => zielLoeschen(z) }, 'Löschen') : null)));
  for (const s of $$('[data-dz-art]')) {
    const art = s.dataset.dzArt, aktiv = art === 'live' ? (E.plattformen.discord.ziel || '1') : (E.meldungen[art].discord_ziel || '1');
    leeren(s, ziele.map(z => el('option', { value: z.id, selected: z.id === aktiv }, z.name + (z.geprueft ? '' : ' (nicht getestet)'))));
    if (art !== 'live') s.closest('label').hidden = !vid;   // 0.21.0 (Wunsch 42): nur ausgeblendet, die Zuordnung bleibt gespeichert
  }
  // Hinweis nur, wenn YouTube überhaupt gewählt ist; „YouTube öffnen“ nur, wenn die Karte sichtbar ist
  const ytDa = ((Z.anzeigen || {}).quellen || ['youtube']).includes('youtube');
  $('#ei-dz-videos-aus').hidden = vid || !ytDa; $('#ei-dz-youtube').hidden = !!TS && !TS.karten.includes('youtube');
}
// 0.21.1: Klick nicht zur Discord-Karte durchreichen – sonst öffnet deren Klick-Handler Discord gleich wieder
$('#ei-dz-youtube').addEventListener('click', e => { e.stopPropagation(); e.preventDefault(); karteOeffnen('youtube'); });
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
  // 0.21.0: Block nur, wenn Videos gemeldet werden (Wunsch 42), Zeilen nur gewählte oder eingerichtete Plattformen (Wunsch 43)
  const m = Z.meldungen || {}, an = videosAn(), zeigP = (Z.anzeigen || {}).plattformen || Object.keys(Z.plattformen);
  $('#ei-video-block').hidden = !an; if (!an) { leeren($('#ei-video-matrix')); return; }
  leeren($('#ei-video-matrix'),
    el('table', { klasse: 'matrix' }, el('tr', {}, el('th', {}, 'Plattform'), el('th', { klasse: 'mitte' }, 'Neues Video'), el('th', { klasse: 'mitte' }, 'Neuer Short'), el('th', { klasse: 'mitte' }, 'Premiere')),
      Object.keys(Z.plattformen).filter(p => zeigP.includes(p)).map(p => el('tr', { 'data-plattform': p }, el('td', {}, NAMEN[p]), ['video', 'short', 'premiere'].map(art => {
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
  if (p === 'obs') {   // 0.17.0: gewähltes Programm – Adresse/Port in dessen Abschnitt, Passwort bzw. Token in dessen Tresor-Eintrag
    const pr = Z.programm || { art: 'obs', geheim: 'passwort' };
    await api('einstellungen_speichern', { [pr.art]: { host: $('#ei-obs-host').value, port: $('#ei-obs-port').value } });
    if (pr.geheim && $('#ei-obs-passwort').value) Z = await api('zugang_speichern', 'obs', { [pr.geheim]: $('#ei-obs-passwort').value });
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
  const ohneIg = seiten.length && !seiten.some(s => s.ig) && (!TS || !TS.start_fertig || (TS.antworten.posten || []).includes('instagram'));
  r.textContent = seiten.length ? `${seiten.length} Seite(n) gefunden – bitte wählen.` + (ohneIg ? ' Instagram nicht mit der Seite verbunden oder nicht zugewiesen.' : '') : 'Keine Seite gefunden. Ist der Systemnutzer der Seite zugewiesen?';
  r.className = 'ergebnis ' + (!seiten.length ? 'fehler' : ohneIg ? 'warn' : 'ok');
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
  if (!await frage(`${p === 'obs' ? progKurz(Z) : NAMEN[p]}: Zugang löschen?`, el('p', {}, 'Die gespeicherten Werte werden aus der Windows-Anmeldeinformationsverwaltung entfernt. Die Plattform postet danach nicht mehr.'), 'Löschen')) return;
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
  const h = $('#ei-links input[name=hauptlink]:checked'), erste = $('#ei-links input[data-sp]');   // 0.21.0: ohne Wahl die erste angehakte bzw. sichtbare Zeile
  E = await api('einstellungen_speichern', { stream: { kanal: $('#ei-kanal').value, links, plattformen: pl, hauptlink: h ? h.value : pl[0] || (erste ? erste.dataset.sp : 'twitch') } });
  meldung('#ei-stream-meldung', 'Gespeichert', 'ok'); einrichtungFuellen(false);
}, '#ei-stream-meldung'));


// ---------- Einrichtungs-Tutorial (Texte aus app/tutorial/, Logik in livepost/tutorial.py) ----------
let TI = null, TS = null, tfSig = '', tfOrt = '', tfFrueh = null, lbKarte = null, lbPlatz = null;
const tfEntwurf = {};   // 0.18.0: Antworten der Baustein-Fragen, angeklickt, aber noch nicht mit „Weiter“ bestätigt
const KP_NAME = { 'testen:obs': 'OBS-Test geklappt', 'testen:discord': 'Discord-Test geklappt', 'testen:x': 'X-Test geklappt',
  'meta:seiten_suchen': 'Seiten gesucht', 'meta:seite_waehlen': 'Facebook-Seite übernommen', 'testen:facebook': 'Facebook-Test geklappt',
  'testen:instagram': 'Instagram-Test geklappt', 'anmelden:twitch': 'Bei Twitch angemeldet', 'testen:twitch': 'Twitch-Test geklappt',
  'anmelden:youtube': 'Bei YouTube angemeldet', 'testen:youtube': 'YouTube-Test geklappt', 'speichern:kick': 'Kick gespeichert', 'testen:kick': 'Kick-Test geklappt',
  'datenschutz:ausfuellen': 'Datenschutz-Text erzeugt', 'datenschutz:ausfuellen-youtube': 'Datenschutz-Text (YouTube) erzeugt', 'datenschutz:pruefen': 'Datenschutz-Seite geprüft',
  'kanal:ausgefuellt': 'Kanal und Link gespeichert', 'einschalten:eine': 'Eine Plattform eingeschaltet', 'programm:gewaehlt': 'Programm gewählt' };
// 0.18.2: testen:obs gilt für das gewählte Programm (Streamlabs, Meld, PRISM, vMix …) – Name aus dem Zustand
function kpName(k) { return k === 'testen:obs' ? `${progKurz(Z)}-Test geklappt` : KP_NAME[k] || k; }

// Markdown aus den Tutorial-Dateien, sicher als DOM (nur Absätze, Listen, Tabellen, **fett**, `code`).
// 0.18.0: Eine Zeile nur mit [[bild: kennung]] (Muster wie pruefen.BILDMARKE) wird zum Bild – direkt nach einem Listenpunkt
// in diesem Punkt (eingerückt, die Liste läuft weiter), sonst als eigener Block. Fehlt die PNG, erscheint nichts (auch keine Marke).
const BILDMARKE = /^\s*\[\[\s*bild:\s*([^\]\s]*)\s*\]\]\s*$/;
function mdZeile(text) {
  const teile = []; const re = /(\*\*[^*]+\*\*)|(`[^`]+`)/g; let pos = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > pos) teile.push(text.slice(pos, m.index));
    teile.push(m[1] ? el('b', {}, m[1].slice(2, -2)) : el('code', {}, m[2].slice(1, -1)));
    pos = m.index + m[0].length;
  }
  if (pos < text.length) teile.push(text.slice(pos));
  return teile;
}
function md(text) {
  const raus = [], zeilen = String(text || '').split('\n'); let i = 0;
  const listeRe = /^(\s*)(\d+\.|[-*])\s+(.*)$/;
  while (i < zeilen.length) {
    const z = zeilen[i];
    if (!z.trim()) { i++; continue; }
    const bm = z.match(BILDMARKE);
    if (bm) { const bild = tfBild(bm[1]); if (bild) raus.push(bild); i++; continue; }
    if (z.trim().startsWith('|')) {
      const tab = el('table');
      for (; i < zeilen.length && zeilen[i].trim().startsWith('|'); i++) {
        const zellen = zeilen[i].trim().replace(/^\||\|$/g, '').split('|').map(x => x.trim());
        if (zellen.every(x => /^:?-+:?$/.test(x))) continue;
        tab.append(el('tr', {}, zellen.map(x => el(tab.rows.length ? 'td' : 'th', {}, mdZeile(x)))));
      }
      raus.push(tab); continue;
    }
    if (listeRe.test(z)) {
      const wurzel = { tiefe: -1, liste: null, kinder: [] }; const stapel = [];
      for (; i < zeilen.length; i++) {
        const bm = zeilen[i].match(BILDMARKE);
        if (bm) { const bild = tfBild(bm[1]); if (bild) stapel[stapel.length - 1].li.append(bild); continue; }
        const m = zeilen[i].match(listeRe);
        if (!m) { if (zeilen[i].trim() && stapel.length && /^\s+/.test(zeilen[i])) { stapel[stapel.length - 1].li.append(' ', ...mdZeile(zeilen[i].trim())); continue; } break; }
        const tiefe = m[1].length, art = /\d/.test(m[2]) ? 'ol' : 'ul';
        while (stapel.length && stapel[stapel.length - 1].tiefe > tiefe) stapel.pop();
        let oben = stapel[stapel.length - 1];
        if (!oben || oben.tiefe < tiefe) {
          const nr = parseInt(m[2], 10), liste = el(art, art === 'ol' && nr > 1 ? { start: nr } : {});   // „3.“ nach einer Unterbrechung zählt weiter
          if (oben) oben.li.append(liste); else raus.push(liste);
          oben = { tiefe, liste, li: null }; stapel.push(oben);
        }
        const li = el('li', {}, mdZeile(m[3])); oben.liste.append(li); oben.li = li;
      }
      continue;
    }
    const absatz = [];
    for (; i < zeilen.length && zeilen[i].trim() && !listeRe.test(zeilen[i]) && !zeilen[i].trim().startsWith('|') && !BILDMARKE.test(zeilen[i]); i++) absatz.push(zeilen[i].trim());
    raus.push(el('p', {}, mdZeile(absatz.join(' '))));
  }
  return el('div', { klasse: 'tf-text' }, raus);
}

const tfBaustein = id => TI && TI.bausteine.find(b => b.id === id);
const tfSchritt = id => { for (const b of (TI ? TI.bausteine : [])) { const s = b.schritte.find(x => x.id === id); if (s) return s; } return null; };
const tfPlan = id => TS && TS.plan.find(p => p.id === id);
const tfFrage = id => TI && TI.fragen.find(f => f.id === id);

async function tfLaden() {
  if (!TI) return;
  const s = await versuch(() => api('tutorial_stand')); if (!s) return;
  TS = s; tfZeichnen(); kartenZeigen(); kurzfassungSetzen();
}
function tfZustandGeaendert() {   // Kontrollpunkte hängen am Zustand – bei Änderung den Tutorial-Stand neu holen
  if (!Z || !TI) return;
  const pl = Z.plattformen, sig = JSON.stringify([Object.values(pl).map(x => [x.zugang, !!x.geprueft]), !!Z.obs_geprueft, Z.obs_passwort,
    ['twitch', 'youtube', 'kick'].map(q => Z[q] && [Z[q].angemeldet, !!Z[q].geprueft, Z[q].eingerichtet, Z[q].unvollstaendig, Z[q].client_id, Z[q].login])]);
  if (sig !== tfSig) { tfSig = sig; tfLaden(); }
}
async function tfMerken(teil) { const s = await versuch(() => api('tutorial_merken', teil)); if (s) { TS = s; tfZeichnen(); kartenZeigen(); kurzfassungSetzen(); } return s; }
// Kurzfassung der Anleitung in der offenen Karte: zu, solange das Tutorial daneben steht; offen, wenn es ausgeblendet ist (oder es keins gibt).
// 0.21.1 (Wunsch des Nutzers): Kurzfassung beim Öffnen einer Karte immer zugeklappt – auch wenn das Tutorial ein- oder ausgeblendet ist
function kurzfassungSetzen() { $$('#ei-lb-inhalt details.kurzfassung').forEach(d => { d.open = false; }); }

// ----- Karten (links) -----
// Stand-Punkt und bis zu zwei Infozeilen je Karte – nur aus Z (Zustand) und für „Dein Kanal“ aus E (Einstellungen); Fehlendes entfällt.
const KARTE_SYMBOL = { obs: 'obs', discord: 'discord', x: 'x', meta: 'facebook', twitch: 'twitch', youtube: 'youtube', kick: 'kick', stream: 'kanal', an: 'einschalten', neu: 'plus' };
function kartenInfo(k, Z, E) {
  const leer = { punkt: 'offen', zeilen: [] }; if (!Z) return leer;
  const P = Z.plattformen || {}, tag = g => g && g.zeit ? 'Getestet ' + String(g.zeit).split(' ')[0] : '';
  const raus = (punkt, ...z) => ({ punkt, zeilen: z.filter(Boolean).map(String).slice(0, 2) });
  // 0.19.0: getestete Plattformen zeigen, ob sie beim Live-Start posten – an, pausiert, aus oder warum nicht (Grund aus api.zustand)
  const post = p => { const x = P[p] || {}, st = pfStand(x);
    if (!x.geprueft) return x.zugang ? raus('warn', 'Gespeichert – bitte testen') : raus('offen', 'Noch kein Zugang');
    return { ...raus(st.punkt, x.geprueft.info || tag(x.geprueft), st.lang), ...(st.titel ? { titel: st.titel } : {}) }; };
  if (k === 'obs') {
    const o = Z.obs || {}, adr = (/\(([^)]+)\)/.exec(o.text || '') || [])[1];
    return o.verbunden ? raus('ok', 'Verbunden', adr) : Z.obs_geprueft ? raus('warn', 'Getestet, gerade nicht verbunden')
      : Z.obs_passwort ? raus('warn', geheimName() + ' gespeichert – bitte testen', progKurz(Z))
      : progOffen(Z) ? raus('offen', 'Programm noch nicht gewählt') : raus('offen', 'Noch nicht verbunden', progKurz(Z));
  }
  if (k === 'discord' || k === 'x') return post(k);
  if (k === 'meta') {
    const st = ['facebook', 'instagram'].map(p => { const x = P[p] || {}; return x.geprueft ? pfStand(x) : x.zugang ? { punkt: 'warn', kurz: 'bitte testen' } : { punkt: 'offen', kurz: 'fehlt' }; });
    const z = ['facebook', 'instagram'].map((p, i) => NAMEN[p] + ': ' + (st[i].punkt === 'ok' ? 'eingeschaltet' : st[i].kurz));
    const da = st.filter(x => x.punkt !== 'offen');   // eine fehlende Plattform zählt nicht, solange die andere eingerichtet ist
    return raus(!da.length ? 'offen' : da.some(x => x.punkt === 'warn') ? 'warn' : 'ok', ...z);
  }
  // 0.21.0 (Wunsch 41): Twitch, YouTube, Kick wie das Programm – Live-Erkennung an, aber gerade nicht verbunden → gelb (zählt nicht als offen)
  const weg = x => !!(x.an && x.erkennung && !x.verbunden);
  if (k === 'twitch') { const t = Z.twitch || {};
    return t.angemeldet ? raus(t.dauerhaft || weg(t) ? 'warn' : 'ok', t.login, t.verbunden ? 'Verbunden' : weg(t) ? 'Gerade nicht verbunden' : t.an ? 'Angemeldet' : 'Angemeldet, aus')
      : t.client_id ? raus('warn', 'Client-ID gespeichert – anmelden') : raus('offen', 'Nicht angemeldet'); }
  if (k === 'youtube') { const y = Z.youtube || {};
    return y.angemeldet ? raus(y.dauerhaft || weg(y) ? 'warn' : 'ok', y.kanal, y.verbunden ? 'Verbunden' : weg(y) ? 'Gerade nicht verbunden' : y.an ? 'Angemeldet' : 'Angemeldet, aus')
      : y.unvollstaendig ? raus('warn', 'Anmeldung nicht abgeschlossen') : y.client_id ? raus('warn', 'Zugang gespeichert – anmelden') : raus('offen', 'Nicht angemeldet'); }
  if (k === 'kick') { const c = Z.kick || {};
    return c.geprueft ? raus(c.dauerhaft || weg(c) ? 'warn' : 'ok', c.slug, c.verbunden ? 'Verbunden' : weg(c) ? 'Gerade nicht verbunden' : c.an ? 'Getestet' : 'Getestet, aus')
      : c.eingerichtet ? raus('warn', c.slug, 'Gespeichert – bitte testen') : raus('offen', 'Nicht eingerichtet'); }
  if (k === 'stream') {
    const s = E && E.stream; if (!s) return leer;
    const n = Object.values(s.links || {}).filter(Boolean).length;
    return s.kanal && n ? raus('ok', s.kanal, n === 1 ? '1 Link' : n + ' Links') : s.kanal || n ? raus('warn', s.kanal, n ? n + ' Link(s), Kanalname fehlt' : 'Noch kein Link') : raus('offen', 'Noch leer');
  }
  if (k === 'an') {   // 0.19.0: je gewählter Plattform eine Zeile „Discord: an / pausiert / aus / kein Zugang …“
    const liste = ((Z.anzeigen || {}).plattformen || Object.keys(P)).filter(p => P[p]);
    if (!liste.length) return raus('offen', 'Noch nichts eingeschaltet');
    const st = liste.map(p => { const x = P[p]; return x.geprueft ? pfStand(x) : { punkt: 'offen', kurz: x.zugang ? 'nicht getestet' : 'kein Zugang' }; });
    const getestet = st.filter((x, i) => P[liste[i]].geprueft), an = st.filter(x => x.punkt === 'ok');
    const punkt = !an.length ? 'offen' : getestet.every(x => x.punkt === 'ok') ? 'ok' : 'warn';
    return { punkt, zeilen: liste.map((p, i) => `${P[p].name || NAMEN[p]}: ${st[i].kurz}`), ...(punkt === 'warn' ? { titel: 'eingerichtet, nicht alles eingeschaltet' } : {}) };
  }
  return leer;
}
// Zustand einer getesteten Post-Plattform beim Live-Start: lang (Karte der Plattform), kurz (Einschalten-Karte), Punkt und Erklärung
function pfStand(x) {
  if (!x.an) return { punkt: 'warn', lang: 'Nicht eingeschaltet', kurz: 'aus', titel: 'eingerichtet, nicht eingeschaltet' };
  if (x.pause) return { punkt: 'warn', lang: 'Pausiert', kurz: 'pausiert', titel: 'eingerichtet, pausiert' };
  if (x.bereit === false && x.grund) return { punkt: 'warn', lang: x.grund, kurz: x.grund, titel: 'eingeschaltet, postet aber nicht: ' + x.grund };
  return { punkt: 'ok', lang: 'Eingeschaltet', kurz: 'an' };
}
const PUNKT_TEXT = { ok: 'eingerichtet', warn: 'angefangen', offen: 'offen' };
function kartenZeigen() {
  const tut = {};
  if (TS) for (const p of TS.plan) tut[p.id] = p;
  $$('#ei-schritte > .schritt, #ei-lb-inhalt > .schritt').forEach(li => {
    const k = li.dataset.schritt;
    if (k !== 'neu') li.hidden = !!TS && !TS.karten.includes(k);
    const kopf = li.querySelector('.schritt-kopf');
    if (!kopf.querySelector('svg.symbol') && KARTE_SYMBOL[k]) { const sy = symbol(KARTE_SYMBOL[k]); if (sy) kopf.prepend(sy); }
    if (k !== 'neu') {
      const info = kartenInfo(k, Z, E);
      let pu = kopf.querySelector('.stand-punkt'), iz = kopf.querySelector('.karten-info');
      if (!pu) { pu = el('span', { klasse: 'stand-punkt', role: 'img' }); kopf.append(pu); }
      if (!iz) { iz = el('div', { klasse: 'karten-info' }); kopf.append(iz); }
      pu.className = 'stand-punkt ' + info.punkt; pu.title = pu.ariaLabel = 'Stand: ' + (info.titel || PUNKT_TEXT[info.punkt]);
      leeren(iz, info.zeilen.map(z => el('span', { title: z }, z)));
    }
    let m = kopf.querySelector('.marke-tut');
    const p = TI && tut[TI.karte_baustein[k]];
    const text = !p || k === 'an' ? '' : p.status === 'fast' ? 'Tutorial: fast fertig' : p.status === 'angefangen' ? `Tutorial: ${p.erledigt} von ${p.gesamt}` : '';
    if (!text) { if (m) m.remove(); return; }
    if (!m) { m = el('span', { klasse: 'marke-tut' }); kopf.append(m); }
    m.textContent = text; m.className = 'marke-tut' + (p.status === 'fast' ? ' fast' : '');
  });
}
$$('#ei-schritte > .schritt').forEach(li => li.addEventListener('click', e => {
  if (li.classList.contains('offen')) return;
  e.preventDefault();
  if (li.dataset.schritt === 'neu') asOeffnen({ aendern: true }); else karteOeffnen(li.dataset.schritt);
}));
function lbOeffnen(inhalt) {
  lbZu(); leeren($('#ei-lb-inhalt'), inhalt); $('#ei-lightbox').hidden = false; $('.ei-lightbox-innen').scrollTop = 0;
}
function lbZu() {
  if (lbKarte) { lbKarte.classList.remove('offen'); lbPlatz.replaceWith(lbKarte); lbKarte = lbPlatz = null; }
  leeren($('#ei-lb-inhalt')); $('#ei-lightbox').hidden = true;
}
$('#ei-lb-x').addEventListener('click', lbZu);
$('#ei-lightbox').addEventListener('click', e => { if (e.target === e.currentTarget) lbZu(); });   // 0.19.0: Klick neben das Kartenfenster schließt
function karteOeffnen(k) {
  const li = $(`#ei-schritte > [data-schritt="${k}"]`); if (!li) return;
  // 0.19.1: Ein leerer Platzhalter in Kartengröße hält den Platz im Raster frei, sonst rutschen die anderen Karten nach
  lbZu(); lbPlatz = el('li', { klasse: 'karte-platz', 'aria-hidden': 'true' }); li.replaceWith(lbPlatz); lbKarte = li; li.classList.add('offen');
  $('#ei-lb-inhalt').append(li); $('#ei-lightbox').hidden = false; $('.ei-lightbox-innen').scrollTop = 0;
  kurzfassungSetzen(); tfZurKarte(k);
}
// Karte geöffnet → passender Baustein im Tutorial; ist der Nutzer dort noch vor dem Schritt mit der Prüfung, bleibt er stehen (Hinweis)
function tfZurKarte(k) {
  if (!TS || !TI || TS.aus) return;
  const b = TI.karte_baustein[k], p = tfPlan(b); if (!p) return;
  const ids = p.schritte.map(s => s.id), pos = ids.indexOf(p.stelle);
  let ziel = -1;
  if (TI.karte_schritt[k]) ziel = ids.indexOf(TI.karte_schritt[k]);
  else {
    const kps = TI.karte_kp[k] || [], passt = i => (tfSchritt(ids[i]).kontrollpunkte || []).some(x => kps.includes(x));
    const alle = ids.map((_, i) => i).filter(passt);
    if (!alle.length) { tfFrueh = null; tfMerken({ aktiv: b }); return; }
    if (pos >= 0 && pos < alle[0]) { tfFrueh = { b, ziel: ids[alle[0]], karte: k }; tfMerken({ aktiv: b }); return; }
    ziel = alle.includes(pos) ? pos : (alle.find(i => !p.schritte[i].erledigt) ?? alle[0]);
  }
  tfFrueh = null;
  if (ziel < 0) { tfMerken({ aktiv: b }); return; }
  tfMerken({ aktiv: b, stelle: { [b]: ids[ziel] } });
}

// ----- Fragen (Start-Fragen im Assistenten assistent.js, spätere Fragen in der Tutorial-Spalte) -----
function bedErfuellt(wert, a) {
  if (!wert) return false;
  return wert.split('|').some(teil => teil.split('&').every(t => {
    const [f, w] = t.split('=').map(x => x.trim()); const x = a[f]; return Array.isArray(x) ? x.includes(w) : x === w;
  }));
}
function startFragen(a) {   // wie sichtbare_fragen() + wann: start
  const gezeigt = [], bekannt = {};
  for (const f of TI.fragen) {
    if (f.zeigen_wenn && !bedErfuellt(f.zeigen_wenn, bekannt)) continue;
    gezeigt.push(f); if (a[f.id] !== undefined) bekannt[f.id] = a[f.id];
  }
  return gezeigt.filter(f => f.wann.includes('start'));
}
function frageFeld(f, wert) {   // spätere Fragen (wann: <baustein>) als Liste; Hilfe hinter dem ?-Knopf (0.15.0)
  const name = 'tf-f-' + f.id + '-b', [knopf, hilfe] = f.hilfe ? hilfeKnopf(f.hilfe) : [null, null];
  return el('div', { klasse: 'tf-frage', 'data-frage': f.id }, el('div', { klasse: 'as-kopf' }, el('p', {}, f.text), knopf), hilfe,
    f.antworten.map(([id, text]) => el('label', {}, el('input', { type: f.art === 'mehrfach' ? 'checkbox' : 'radio', name, value: id,
      checked: Array.isArray(wert) ? wert.includes(id) : wert === id }), el('span', {}, text))));
}
function fragenWerte(behaelter) {
  const a = {};
  behaelter.querySelectorAll('[data-frage]').forEach(d => {
    const f = tfFrage(d.dataset.frage), an = [...d.querySelectorAll('input:checked')].map(i => i.value);
    a[f.id] = f.art === 'mehrfach' ? an : (an[0] || '');
  });
  return a;
}
// 0.19.0: zwei Knöpfe im festen Kopf – „Einrichtung“ (Einstiegsfragen) und „Tutorial“ (ein/aus, Zustand über aria-pressed)
$('#ei-assistent-knopf').prepend(symbol('einrichtung')); $('#ei-tutorial-knopf').prepend(symbol('help'));
$('#ei-assistent-knopf').addEventListener('click', () => asOeffnen({ aendern: true }));
// 0.20.0 (Wunsch 40): „Tutorial“ klappt nur den Inhalt ein und aus, die Leiste bleibt; ist es ganz aus (Einstellungen), schaltet der Knopf es an und offen
$('#ei-tutorial-knopf').addEventListener('click', () => { if (!TS) return; if (TS.aus) tfMerken({ aus: false, zu: false }); else tfMerken({ zu: !TS.zu }); });
$('#tf-zoom').addEventListener('click', () => { $('#tf-zoom').hidden = true; });

// ----- Tutorial (rechts) -----
// 0.18.0: zwei Spalten – Lesespalte (role=tabpanel, scrollt) und Tab-Leiste rechts (role=tablist, bleibt stehen);
// im schmalen Tutorial (Container-Abfrage) steht die Leiste waagerecht oben. Ein Tab je Baustein im Plan, mit Symbol, Titel und Stand.
const TAB_STAND = { fertig: 'fertig' };
// 0.18.1 (Wunsch 39): „fast“ hat einen Grund – Datenschutzerklärung offen (wie bisher), Test in der App fehlt, oder beides
// 0.18.2: „app“ = offen sind nur Schritte, die die App ohne Test prüft (z. B. Kanal speichern, Plattform einschalten)
const FAST_KURZ = { datenschutz: 'fast fertig – Datenschutzerklärung offen', test: 'fast fertig – Test in der App fehlt', beides: 'fast fertig – Test und Datenschutzerklärung offen',
  app: 'fast fertig – in der App fehlt noch etwas' };
const FAST_SATZ = { datenschutz: 'Fast fertig – die Datenschutzerklärung ist noch offen.', test: 'Fast fertig – der Test in der App fehlt noch.',
  beides: 'Fast fertig – der Test in der App und die Datenschutzerklärung fehlen noch.' };
function fastSatz(p) {
  if (p.fast_grund !== 'app') return FAST_SATZ[p.fast_grund] || FAST_SATZ.datenschutz;
  const o = p.schritte.find(x => !x.erledigt);
  return `Fast fertig – in der App fehlt noch: ${o ? tfSchritt(o.id).titel : 'ein Schritt'}.`;
}
// 0.20.0: Kurzmeldung oben neben der Leiste (role=status), nach 4 s wieder weg
let tfKurzTimer = null;
function tfKurzmeldung(text) {
  const m = $('#tf-kurzmeldung'); m.textContent = text; m.hidden = false; clearTimeout(tfKurzTimer);
  tfKurzTimer = setTimeout(() => { m.hidden = true; m.textContent = ''; }, 4000);
}
function tfTabStand(p) { return p.status === 'fertig' ? ['✔', 'ok'] : p.status === 'fast' ? ['●', 'fast'] : [`${p.erledigt}/${p.gesamt}`, '']; }
function tfZeichnen() {
  const aus = !TS || TS.aus, zu = !aus && !!TS.zu;   // 0.20.0: zu = eingeklappt (nur die schmale Leiste), aus = ganz weg
  $('#tf').hidden = aus; $('#tf').classList.toggle('zu', zu);
  $('#ei-spalten').classList.toggle('ohne-tutorial', aus); $('#ei-spalten').classList.toggle('tutorial-zu', zu);
  $('#ei-tutorial-knopf').hidden = !TS; $('#ei-tutorial-knopf').setAttribute('aria-pressed', aus || zu ? 'false' : 'true');
  if (aus) return;
  const lesen = [];
  if (TS.eingerichtet && TS.eingerichtet.length && TI.hinweis_eingerichtet)   // 0.15.0: „Postet die App bei dir schon?“
    lesen.push(el('div', { klasse: 'tf-hinweis tf-text', id: 'tf-eingerichtet' }, md(TI.hinweis_eingerichtet)));
  if (!TS.start_fertig && !zu) {   // 0.13.0: solange keine Plattform gewählt ist, nur der Hinweis für die Einrichtung
    lesen.push(el('div', { klasse: 'tf-hinweis', id: 'tf-ohne-antworten' }, el('p', {}, 'Noch keine Plattform gewählt. Beantworte die Fragen oder klick links auf „Plattform hinzufügen“ – dann zeige ich dir nur, was du brauchst.'),
      el('button', { klasse: 'knopf knopf-rot klein', id: 'tf-popup-oeffnen', onclick: () => asOeffnen({ aendern: true }) }, 'Fragen beantworten')));
    leeren($('#tf'), el('div', { klasse: 'tf-rahmen ohne-tabs' }, el('div', { klasse: 'tf-panel', id: 'tf-panel' }, lesen))); return;
  }
  const p = zu ? null : tfPlan(TS.aktiv);
  if (p) lesen.push(tfBausteinInhalt(p));
  const tabs = (TS.start_fertig ? TS.plan : []).map(x => {
    const an = x.id === TS.aktiv, [st, stk] = tfTabStand(x), info = x.status === 'fast' ? FAST_KURZ[x.fast_grund] || FAST_KURZ.datenschutz : TAB_STAND[x.status] || `${x.erledigt} von ${x.gesamt} erledigt`;
    return el('button', { type: 'button', role: 'tab', klasse: 'tf-tab', id: 'tf-tab-' + x.id, 'data-baustein': x.id, 'aria-selected': an ? 'true' : 'false',
      'aria-controls': zu ? null : 'tf-panel', tabindex: an ? '0' : '-1', title: `${x.titel} – ${info}`, 'aria-label': `${x.titel}, ${info}`,
      // 0.20.0: Klick auf ein Logo öffnet den Inhalt dieser Plattform – eingeklappt auch das Logo der gerade aktiven
      onclick: () => { if (!TS.zu && x.id === TS.aktiv) return; tfFrueh = null; tfMerken({ aktiv: x.id, zu: false }); } },
      symbol(KARTE_SYMBOL[x.id === 'kanal' ? 'stream' : x.id] || x.id) || symbol('dots'),
      el('span', { klasse: 'tf-tab-name' }, x.titel), el('span', { klasse: 'tf-tab-stand ' + stk, 'aria-hidden': 'true' }, st));
  });
  const liste = el('div', { role: 'tablist', id: 'tf-tabs', 'aria-label': 'Tutorials', 'aria-orientation': 'vertical', onkeydown: tfTabTaste }, tabs);
  const leiste = el('div', { klasse: 'tf-leiste', id: 'tf-leiste' }, liste,
    el('button', { klasse: 'knopf-text tf-neu', id: 'tf-plattform', title: 'Plattform hinzufügen oder Antworten ändern', 'aria-label': 'Plattform hinzufügen', onclick: () => asOeffnen({ aendern: true }) },
      symbol('plus'), el('span', {}, 'Plattform hinzufügen')));
  const fokus0 = document.activeElement && document.activeElement.closest && document.activeElement.closest('#tf-tabs [role=tab]');
  if (zu) {   // eingeklappt: nur die Leiste (Logo und Stand je Plattform, Name im Tooltip, „+“), an derselben Stelle rechts
    leeren($('#tf'), el('div', { klasse: 'tf-rahmen' }, leiste)); tfOrt = '';
    if (fokus0) { const t = $(`#tf-tabs [data-baustein="${fokus0.dataset.baustein}"]`); if (t) tfTabFokus(t); }
    tfRichtung(); return;
  }
  const panel = el('div', { klasse: 'tf-panel', id: 'tf-panel', role: 'tabpanel', tabindex: '0', 'aria-labelledby': 'tf-tab-' + TS.aktiv }, lesen);
  const ort = TS.aktiv + '/' + (p ? p.stelle + '/' + p.fragen.length : '');
  const alt = $('#tf-panel') ? $('#tf-panel').scrollTop : 0, fokus = document.activeElement && document.activeElement.closest && document.activeElement.closest('#tf-tabs [role=tab]');
  leeren($('#tf'), el('div', { klasse: 'tf-rahmen' }, panel, leiste));
  panel.scrollTop = ort === tfOrt ? alt : 0; tfOrt = ort;
  if (fokus) { const t = $(`#tf-tabs [data-baustein="${fokus.dataset.baustein}"]`); if (t) { tfTabFokus(t); } }
  tfRichtung(); tfTabSichtbar();
}
// Schmal (Leiste waagerecht): den gewählten Tab in den sichtbaren Bereich der Reihe schieben, ohne die Seite zu scrollen
function tfTabSichtbar() {
  const l = $('#tf-tabs'), t = l && l.querySelector('[aria-selected="true"]'); if (!t || l.scrollWidth <= l.clientWidth) return;
  if (t.offsetLeft < l.scrollLeft || t.offsetLeft + t.offsetWidth > l.scrollLeft + l.clientWidth) l.scrollLeft = Math.max(0, t.offsetLeft - 8);
}
// Tastatur in der Tab-Leiste: Pfeile (hoch/runter, waagerecht auch links/rechts) und Pos1/Ende bewegen den Fokus, Enter/Leertaste wählt (Knopf).
function tfTabFokus(t) { $$('#tf-tabs [role=tab]').forEach(x => { x.tabIndex = x === t ? 0 : -1; }); t.focus({ preventScroll: true }); t.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
function tfTabTaste(e) {
  const l = $$('#tf-tabs [role=tab]'), i = l.indexOf(document.activeElement); if (i < 0) return;
  const ziel = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: l.length - 1 }[e.key];
  if (ziel === undefined) return;
  e.preventDefault(); tfTabFokus(l[(ziel + l.length) % l.length]);
}
// aria-orientation folgt der Lage der Leiste (Container-Abfrage im CSS)
function tfRichtung() { const l = $('#tf-tabs'); if (l) l.setAttribute('aria-orientation', getComputedStyle(l).flexDirection.startsWith('row') ? 'horizontal' : 'vertical'); }
new ResizeObserver(() => { tfRichtung(); tfTabSichtbar(); }).observe($('#tf'));
function tfBausteinInhalt(p) {
  if (p.fragen.length) {   // Fragen zu Beginn des Bausteins (wann: <baustein>)
    // 0.18.0: angeklickte, noch nicht bestätigte Antworten überstehen ein Neuzeichnen der Spalte (tfEntwurf)
    const box = el('div', { id: 'tf-bfragen', onchange: () => Object.assign(tfEntwurf, fragenWerte(box)) }, el('p', { klasse: 'gedimmt klein' }, 'Kurz vorab, damit du nur die nötigen Schritte siehst:'),
      p.fragen.map(id => frageFeld(tfFrage(id), tfEntwurf[id] !== undefined ? tfEntwurf[id] : TS.antworten[id])));
    const fehler = el('p', { klasse: 'ergebnis fehler' });
    return [box, fehler, el('div', { klasse: 'knopfreihe' }, el('button', { klasse: 'knopf knopf-rot klein', id: 'tf-bfragen-ok', onclick: async () => {
      const a = fragenWerte(box);
      for (const id of p.fragen) if (!a[id]) { fehler.textContent = 'Bitte beantworten: ' + tfFrage(id).text; return; }
      try { TS = await api('tutorial_antworten', a, p.id); p.fragen.forEach(id => delete tfEntwurf[id]); tfZeichnen(); kartenZeigen(); zustandLaden(); } catch (e) { fehler.textContent = e.message; }
    } }, 'Weiter'))];
  }
  if (!p.schritte.length) return el('p', { klasse: 'gedimmt' }, 'Für deine Antworten gibt es hier keine Schritte.');
  const ids = p.schritte.map(s => s.id), pos = Math.max(0, ids.indexOf(p.stelle)), s = tfSchritt(ids[pos]), st = p.schritte[pos];
  const teile = [];
  if (p.status === 'fertig') teile.push(el('p', { klasse: 'tf-fertig' }, p.auto ? 'Erledigt ✔ – der Test hat geklappt.' : 'Alle Schritte erledigt ✔'));
  if (p.status === 'fast') teile.push(el('p', { klasse: 'tf-frueh', id: 'tf-fast' }, fastSatz(p)));
  teile.push(el('details', { klasse: 'tf-auf' }, el('summary', {}, `Alle Schritte (${p.erledigt} von ${p.gesamt} erledigt)`),
    el('ol', { klasse: 'tf-liste', id: 'tf-liste' }, p.schritte.map((x, i) => el('li', {}, el('button', { klasse: (x.erledigt ? 'erledigt' : '') + (i === pos ? ' aktuell' : ''), 'data-zu': x.id,
      onclick: () => { tfFrueh = null; tfMerken({ stelle: { [p.id]: x.id } }); } }, el('span', {}, x.erledigt ? '✔' : i === pos ? '→' : '○'), el('span', {}, `${i + 1}. ${tfSchritt(x.id).titel}`)))))));
  if (tfFrueh && tfFrueh.b === p.id) {
    const zi = ids.indexOf(tfFrueh.ziel);
    if (zi > pos) fruehHinweis(teile, zi, pos, tfFrueh.ziel, p);
  }
  teile.push(tfSchrittAnsicht(p, s, st, pos));
  return teile;
}
function fruehHinweis(teile, zi, pos, ziel, p) {
  teile.push(el('div', { klasse: 'tf-frueh', id: 'tf-frueh' }, el('p', {}, `Für diese Karte brauchst du erst die Schritte bis „${tfSchritt(ziel).titel}“ (Schritt ${zi + 1}). Du bist bei Schritt ${pos + 1}.`),
    el('button', { klasse: 'knopf knopf-rand klein', id: 'tf-frueh-zu', onclick: () => { tfFrueh = null; tfMerken({ stelle: { [p.id]: ziel } }); } }, `Zum Schritt ${zi + 1}`)));
}
function tfSchrittAnsicht(p, s, st, pos) {
  const b = tfBaustein(p.id), letzter = pos === p.schritte.length - 1;
  const kps = s.kontrollpunkte || [];
  const weiterGeht = !s.pflicht || st.kp_ok;
  // 0.18.1 (Wunsch 39): Schritte mit Kontrollpunkt hakt nur der echte Test ab – „Weiter“ blättert dort nur, kein „Hab ich schon“
  const mitTest = kps.length > 0, echterTest = kps.some(k => k.startsWith('testen:'));
  const weiter = async (alsErledigt) => {
    const teil = {}; tfFrueh = null;
    if (alsErledigt && !mitTest && !st.erledigt) teil.erledigt = { [s.id]: true };
    if (!letzter) teil.stelle = { [p.id]: p.schritte[pos + 1].id };
    else {   // 0.20.0: nächster nicht fertiger Baustein – zuerst dahinter, sonst vom Anfang
      const i = TS.plan.findIndex(x => x.id === p.id), offen = x => x.id !== p.id && x.status !== 'fertig';
      const n = TS.plan.slice(i + 1).find(offen) || TS.plan.slice(0, Math.max(i, 0)).find(offen); if (n) teil.aktiv = n.id;
    }
    await tfMerken(teil);
    // alles fertig → Inhalt einklappen und kurz bestätigen; ist nur der aktuelle noch nicht fertig, bleibt das Tutorial stehen
    if (letzter && !teil.aktiv && TS && TS.plan.length && TS.plan.every(x => x.status === 'fertig')) { await tfMerken({ zu: true }); tfKurzmeldung('Alles eingerichtet ✔'); }
  };
  const knoepfe = [el('button', { klasse: 'knopf knopf-rand klein', id: 'tf-zurueck', disabled: pos === 0, onclick: () => { tfFrueh = null; tfMerken({ stelle: { [p.id]: p.schritte[pos - 1].id } }); } }, 'Zurück')];
  if (!mitTest && !st.erledigt) knoepfe.push(el('button', { klasse: 'knopf knopf-rand klein', id: 'tf-habich', onclick: () => weiter(true) }, 'Hab ich schon'));
  const karte = kps.map(k => TI.kp_karte[k]).find(Boolean) || Object.keys(TI.karte_schritt).find(k => TI.karte_schritt[k] === s.id);
  if (karte) knoepfe.push(el('button', { klasse: 'knopf knopf-rand klein', id: 'tf-karte', onclick: () => karteOeffnen(karte) }, 'Karte öffnen'));
  const form = kps.find(k => TI.vorlagen[k]);
  if (form) knoepfe.push(el('button', { klasse: 'knopf knopf-rand klein', id: 'tf-formular', onclick: () => formularOeffnen(form) }, 'Formular öffnen'));
  if (kps.includes('datenschutz:pruefen')) knoepfe.push(el('button', { klasse: 'knopf knopf-rand klein', id: 'tf-seite', onclick: seiteOeffnen }, 'Seitenprüfung öffnen'));
  knoepfe.push(el('button', { klasse: 'knopf knopf-rot klein', id: 'tf-weiter', disabled: !weiterGeht, title: weiterGeht ? '' : 'Pflicht-Schritt: erst, wenn die Prüfung geklappt hat',
    onclick: () => weiter(true) }, letzter ? 'Fertig' : 'Weiter'));
  if (mitTest && !s.pflicht && !st.erledigt) knoepfe.push(el('span', { klasse: 'gedimmt klein', id: 'tf-selbst' },
    echterTest ? 'Wird von selbst abgehakt, sobald der Test geklappt hat.' : 'Wird von selbst abgehakt, sobald es in der App erledigt ist.'));
  const WIE = { kontrollpunkt: echterTest ? 'erledigt ✔ (Test geklappt)' : s.pflicht ? 'erledigt ✔ (Prüfung geklappt)' : 'erledigt ✔ (in der App erledigt)',
    manuell: 'erledigt ✔', auto: 'erledigt ✔ (Test geklappt)' };
  return el('article', { klasse: 'tf-schritt', 'data-schritt': s.id },
    el('p', { klasse: 'tf-ort' }, [b.titel, s.abschnitt].filter(Boolean).join(' › ') + ` · Schritt ${pos + 1} von ${p.gesamt}` + (st.erledigt ? ' · ' + WIE[st.wie] : '')),
    el('h3', {}, s.titel),
    s.pflicht ? el('p', { klasse: 'tf-frueh klein' }, 'Pflicht-Schritt: Weiter geht es hier erst, wenn die Prüfung geklappt hat. Andere Plattformen kannst du trotzdem einrichten.') : null,
    el('h4', {}, 'Was machst du gerade?'), md(s.was),
    el('h4', {}, 'Warum brauchst du das?'), md(s.warum),
    el('div', { klasse: 'tf-kasten' + (s.hinweis ? ' ' + s.hinweis : '') }, s.hinweis ? el('b', {}, s.hinweis === 'kosten' ? 'Kosten' : 'Sicherheit') : null, el('h4', {}, "So geht's"), md(s.so),
      s.bild && !tfHatMarke(s) ? tfBild(s.bild) : null),   // Übergang: altes Feld „bild:“ ohne Marke → am Ende von „So geht's“
    s.links.length ? el('div', { klasse: 'knopfreihe' }, s.links.filter(l => TI.links[l]).map(l => el('button', { klasse: 'knopf-text', 'data-tf-link': l, onclick: () => versuch(() => api('link_oeffnen', l)) }, TI.links[l] + ' ↗'))) : null,
    s.begriffe.filter(x => TI.begriffe[x]).map(x => el('details', { klasse: 'tf-begriff', 'data-begriff': x }, el('summary', {}, TI.begriffe[x].titel), md(TI.begriffe[x].text))),
    el('details', { klasse: 'tf-auf' }, el('summary', {}, 'Woran erkenne ich, dass ich das schon habe?'), md(s.woran)),
    el('details', { klasse: 'tf-auf' }, el('summary', {}, 'Typische Fehler'), md(s.fehler)),
    kps.length ? el('ul', { klasse: 'tf-kp' }, kps.map(k => el('li', { klasse: TS.kontrollpunkte[k] ? 'ok' : '' }, (TS.kontrollpunkte[k] ? '✔ ' : '○ ') + kpName(k)))) : null,
    st.wie === 'manuell' && !mitTest ? el('button', { klasse: 'knopf-text klein', id: 'tf-offen', onclick: () => tfMerken({ erledigt: { [s.id]: false } }) }, 'Doch nicht erledigt') : null,
    el('div', { klasse: 'knopfreihe' }, knoepfe));
}
function tfHatMarke(s) { return [s.was, s.warum, s.so, s.woran, s.fehler].some(t => String(t || '').split('\n').some(z => BILDMARKE.test(z))); }
// Screenshot in voller Breite der Lesespalte, Klick vergrößert. Unbekannte Kennung oder fehlende PNG → null (es erscheint nichts).
function tfBild(k) {
  if (!TI || !TI.bilder[k] || !TI.bilder[k].da) return null;
  const knopf = el('button', { klasse: 'tf-bild', title: 'Vergrößern', 'data-bild': k, onclick: () => { $('#tf-zoom-bild').src = img.src; $('#tf-zoom-bild').alt = TI.bilder[k].text; $('#tf-zoom').hidden = false; } });
  const img = el('img', { alt: TI.bilder[k].text }); knopf.append(img);
  api('tutorial_bild', k).then(d => { if (d) img.src = d; else knopf.remove(); }).catch(() => knopf.remove());
  return knopf;
}

// ----- Datenschutz: Formular und Seitenprüfung (Lightbox links) -----
function formularOeffnen(kp) {
  const v = TI.vorlagen[kp], werte = TS.formular || {};
  const felder = v.felder.map(f => el('label', { klasse: 'feld' }, f.text + (f.pflicht ? '' : ''),
    el('input', { type: f.art === 'email' ? 'email' : 'text', 'data-feld': f.id, maxlength: 300, value: werte[f.id] !== undefined ? werte[f.id] : f.vorschlag, autocomplete: 'off' })));
  const erg = el('div', { id: 'df-ergebnis' });
  const ok = TS.formular_ok[kp];
  lbOeffnen([el('h2', {}, kp.endsWith('youtube') ? 'Datenschutzerklärung (YouTube)' : 'Datenschutzerklärung (Meta)'),
    el('div', { id: 'df-felder' }, felder),
    el('div', { klasse: 'knopfreihe' }, el('button', { klasse: 'knopf knopf-rot', id: 'df-erzeugen', onclick: async () => {
      const w = {}; $$('#df-felder [data-feld]').forEach(i => { w[i.dataset.feld] = i.value; });
      const r = await versuch(() => api('tutorial_formular', kp, w)); if (!r) return;
      TS = r.stand; tfZeichnen(); kartenZeigen();
      if (!r.ok) { leeren(erg, el('ul', { klasse: 'ergebnis fehler' }, r.probleme.map(x => el('li', {}, x)))); return; }
      const ta = el('textarea', { klasse: 'lb-text', id: 'df-text', readonly: true }); ta.value = r.text;
      const kopiert = el('span', { klasse: 'meldung' });
      leeren(erg, el('p', { klasse: 'ergebnis ok' }, 'Text erzeugt ✔ – jetzt kopieren und veröffentlichen (siehe Tutorial).'), ta,
        el('div', { klasse: 'knopfreihe' }, el('button', { klasse: 'knopf knopf-rand', id: 'df-kopieren', onclick: async () => {
          try { await navigator.clipboard.writeText(ta.value); } catch (e) { ta.select(); document.execCommand('copy'); }
          kopiert.textContent = 'Kopiert'; kopiert.className = 'meldung ok';
        } }, 'Kopieren'), kopiert));
    } }, 'Text erzeugen')),
    ok ? el('p', { klasse: 'gedimmt klein' }, 'Schon einmal erzeugt. „Text erzeugen“ zeigt ihn wieder an.') : null, erg]);
}
function seiteOeffnen() {
  const s = TS.seite || {};
  const eingabe = el('input', { id: 'ds-url', type: 'url', maxlength: 500, value: s.url || '', placeholder: 'https://sites.google.com/view/…', autocomplete: 'off' });
  const erg = el('div', { id: 'ds-ergebnis' }, s.geprueft ? el('p', { klasse: 'ergebnis ok' }, `Datenschutzerklärung geprüft ✔ (${s.geprueft})`) : null);
  lbOeffnen([el('h2', {}, 'Datenschutz-Seite prüfen'),
    el('p', { klasse: 'gedimmt klein' }, 'Die App ruft die Adresse einmal ab (ohne Anmeldung) und prüft den sichtbaren Text. Es wird nichts gesendet.'),
    el('label', { klasse: 'feld' }, 'Adresse der veröffentlichten Datenschutzerklärung', eingabe),
    el('div', { klasse: 'knopfreihe' }, el('button', { klasse: 'knopf knopf-rot', id: 'ds-pruefen', onclick: async () => {
      leeren(erg, el('p', { klasse: 'ergebnis' }, 'Prüfe …'));
      const r = await versuch(() => api('tutorial_seite_pruefen', eingabe.value)); if (!r) { leeren(erg); return; }
      TS = r.stand; tfZeichnen(); kartenZeigen();
      leeren(erg, r.ok ? el('p', { klasse: 'ergebnis ok' }, `Datenschutzerklärung geprüft ✔ (${TS.seite.geprueft})`) : el('ul', { klasse: 'ergebnis fehler' }, r.probleme.map(x => el('li', {}, x))));
    } }, 'Prüfen')), erg]);
}

// ---------- Vorlagen ----------
let voP = 'discord', voArt = 'live', voTimer = null;
let voListe = [''], voGespeicherteListe = [''], voNr = 0;   // Textvarianten der offenen Vorlage (bearbeitet / gespeichert), aktive Nummer (ab 0)
const voEntwurf = {};   // ungespeicherte Varianten anderer Reiter („In andere Plattform kopieren“), Schlüssel „art:plattform“
const PH_GRUPPEN = [['Stream', ['titel', 'spiel', 'kanal', 'plattform', 'link']], ['Links', ['twitch', 'youtube', 'kick']], ['Zeit', ['datum', 'uhrzeit']], ['Video', ['beschreibung']]];
const FORMAT_NAME = { fett: 'Fett (Strg+B)', kursiv: 'Kursiv (Strg+I)', unter: 'Unterstrichen (Strg+U)', durch: 'Durchgestrichen', spoiler: 'Spoiler – erst nach Klick lesbar', zitat: 'Zitat' };
async function vorlagenLaden() {
  E = await versuch(() => api('einstellungen')); if (!E) return;
  if (!Z) await zustandLaden();
  vorlagenArten(false); vorlageZeigen(voP);
}
function voGespeichertFuer(p, art = voArt) {
  const t = art === 'live' ? E.plattformen[p].text : E.meldungen[art].texte[p];
  const w = art === 'live' ? (E.plattformen[p].varianten || []) : ((E.meldungen[art].varianten || {})[p] || []);
  return [t, ...w];
}
function voText(p) { return voGespeichertFuer(p)[0]; }
function voMerken() { voListe[voNr] = $('#vo-text').value; }
function voUngespeichert() { voMerken(); return voEbGeaendert || JSON.stringify(variantenOrdnen(voListe)) !== JSON.stringify(variantenOrdnen(voGespeicherteListe)); }
// ---------- Embed-Nachrichten im Vorlagen-Editor (0.13.0, embed.js) ----------
let voEb = null, voEbDesign = { haupt: null, ende: null }, voEbTab = 'haupt', voEbGeaendert = false, voEbTimer = null;
const EB_TAB_NAME = { live: 'Live-Start', video: 'Neues Video', short: 'Neuer Short', premiere: 'Premiere' };
async function voEbLaden(c, video) {
  voEbTab = 'haupt'; voEbGeaendert = false;
  voEbDesign = { haupt: c.nachricht || await api('embed_standard', voArt), ende: video ? null : (c.ende_nachricht || null) };
  $('#vo-embed-tab-haupt').textContent = EB_TAB_NAME[voArt]; $('[data-embed="ende"]').hidden = video;
  voEbTabZeigen();
}
function voEbTabZeigen() {
  $$('.eb-tab').forEach(k => { const an = k.dataset.embed === voEbTab; k.classList.toggle('aktiv', an); k.setAttribute('aria-selected', an ? 'true' : 'false'); });
  voEb = embedEditor($('#vo-embed'), voEbDesign[voEbTab], { video: voArt !== 'live', aenderung: voEbAenderung });
}
function voEbAenderung() {
  voEbDesign[voEbTab] = voEb.wert(); voEbGeaendert = true; geaendert();
  clearTimeout(voEbTimer); voEbTimer = setTimeout(vorschauHolen, 300);
}
$$('.eb-tab').forEach(k => k.addEventListener('click', () => versuch(async () => {
  if (voEb) voEbDesign[voEbTab] = voEb.wert();
  voEbTab = k.dataset.embed;
  if (voEbTab === 'ende' && !voEbDesign.ende) voEbDesign.ende = await api('embed_standard', 'live', true, voEbDesign.haupt);
  voEbTabZeigen(); vorschauHolen();
})));
$('#vo-embed-standard').addEventListener('click', () => versuch(async () => {
  voEbDesign[voEbTab] = voEbTab === 'ende' ? await api('embed_standard', 'live', true, voEbDesign.haupt) : await api('embed_standard', voArt);
  voEb.setzen(voEbDesign[voEbTab]); voEbAenderung();
}));
function voPunkte() {
  $$('#s-vorlagen .reiter-knopf').forEach(k => k.classList.toggle('ungespeichert', k.dataset.vorlage === voP ? voUngespeichert() : !!voEntwurf[voArt + ':' + k.dataset.vorlage]));
}
function vorlageZeigen(p) {
  voP = p; voEbGeaendert = false; $$('#s-vorlagen .reiter-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.vorlage === p));
  $$('#s-vorlagen .reiter-knopf').forEach(k => { if (!k.querySelector('svg.symbol')) { const sy = symbol(k.dataset.vorlage); if (sy) k.prepend(sy); } });
  $$('.art-knopf').forEach(k => k.classList.toggle('aktiv', k.dataset.art === voArt));
  const video = voArt !== 'live';
  const namen = new Map(E.platzhalter.filter(x => video || !x.nur_video).map(x => [x.name, x]));
  leeren($('#vo-platzhalter'), PH_GRUPPEN.map(([g, liste]) => liste.filter(n => namen.has(n))).map((liste, i) => liste.length ? el('div', { klasse: 'ph-gruppe' },
    el('p', { klasse: 'ph-titel' }, PH_GRUPPEN[i][0]), el('div', { klasse: 'chips' }, liste.map(n => { const x = namen.get(n);
      return el('button', { klasse: 'chip', title: video ? x.text_video : x.text, 'data-ph': n, onclick: () => { $('#vo-ph-menue').hidden = true; $('#vo-ph-knopf').setAttribute('aria-expanded', 'false'); voEinfuegen('{' + n + '}'); } }, '{' + n + '}'); }))) : null));
  voGespeicherteListe = voGespeichertFuer(p);
  voListe = [...(voEntwurf[voArt + ':' + p] || voGespeicherteListe)]; delete voEntwurf[voArt + ':' + p]; voNr = 0;
  $('#vo-text').value = voListe[0];
  $$('[data-format]').forEach(k => { k.disabled = p !== 'discord'; k.title = p === 'discord' ? FORMAT_NAME[k.dataset.format] : `${NAMEN[p]} kann keine Formatierung – die Zeichen würden mitgepostet.`; });
  $('#vo-discord-extra').hidden = p !== 'discord';
  $('#vo-bild-kasten').hidden = video; $('#vo-video-hinweis').hidden = !video; $('#vo-bild-kasten').open = p === 'instagram';
  if (p === 'discord') {
    const c = video ? E.meldungen[voArt] : E.plattformen.discord;
    $('#vo-rolle').value = c.rolle || ''; $('#vo-ping').checked = !!c.ping;
    $('#vo-ping-text').textContent = { live: 'Rolle beim Live-Start anpingen', video: 'Rolle bei neuen Videos anpingen', short: 'Rolle bei neuen Shorts anpingen', premiere: 'Rolle bei Premieren anpingen' }[voArt];
    const zid = video ? E.meldungen[voArt].discord_ziel : (E.plattformen.discord.ziel || '1'), z = ((Z && Z.discord_ziele) || []).find(x => x.id === zid);
    $('#vo-discord-ziel').textContent = `Geht in den Kanal „${z ? z.name : 'Hauptkanal'}“ – ändern unter Einrichtung → Karte „Discord“.`;
    $('#vo-karte').checked = !!c.karte; $('#vo-ende').hidden = video; $('#vo-embed-bereich').hidden = !c.karte;
    voEbLaden(c, video).then(() => vorschauHolen());
    if (!video) { $('#vo-ende-an').checked = !!c.ende_aendern; $('#vo-ende-text').value = c.ende_text || ''; $('#vo-ende-text').disabled = !c.ende_aendern; }
    $('#vo-discord-stand').textContent = `· Ping ${c.ping && c.rolle ? 'an' : 'aus'} · ${c.karte ? 'Embed' : 'Text'}` + (!video && c.ende_aendern ? ' · nach dem Stream ändern' : '') + ` · ${z ? z.name : 'Hauptkanal'}`;
  }
  $('#vo-bild-hinweis').textContent = {
    x: 'PNG, JPEG, GIF oder WEBP, höchstens 5 MB. Mit Bild zeigt X keine Linkkarte – der Link bleibt im Text.',
    discord: 'PNG, JPEG, GIF oder WEBP, höchstens 10 MB. Wird als Anhang unter der Nachricht gezeigt.',
    facebook: 'Mit Bild wird es ein Foto-Beitrag (Link steht im Text), ohne Bild ein Beitrag mit Linkkarte. Höchstens 10 MB.',
    instagram: 'PFLICHT für Instagram: JPEG oder PNG, Seitenverhältnis 4:5 bis 1,91:1 (am besten quadratisch, z. B. 1080 × 1080), höchstens 8 MB.' }[p];
  meldung('#vo-meldung', ''); if (!video) bildZeigen(); voVariantenZeigen(); voHervorheben(); voPunkte(); vorschauHolen();
}
function voVariantenZeigen() {
  leeren($('#vo-varianten-liste'), voListe.map((_, i) => el('button', { klasse: 'var-knopf' + (i === voNr ? ' aktiv' : ''), 'data-variante': i + 1, title: `Variante ${i + 1}`,
    onclick: () => { voMerken(); voNr = i; $('#vo-text').value = voListe[i]; voVariantenZeigen(); voHervorheben(); vorschauHolen(); } }, String(i + 1))));
  $('#vo-variante-neu').hidden = voListe.length >= 5; $('#vo-variante-weg').hidden = voListe.length < 2;
}
$('#vo-variante-neu').addEventListener('click', () => {
  voMerken(); if (voListe.length >= 5) return;
  voListe.push(''); voNr = voListe.length - 1; $('#vo-text').value = ''; voVariantenZeigen(); voHervorheben(); geaendert(); vorschauHolen(); $('#vo-text').focus();
});
$('#vo-variante-weg').addEventListener('click', async () => {
  if (voListe.length < 2 || !await frage(`Variante ${voNr + 1} löschen?`, el('p', {}, 'Der Text dieser Variante wird entfernt. Gespeichert wird erst mit „Speichern“.'), 'Löschen')) return;
  voListe.splice(voNr, 1); voNr = Math.max(0, voNr - 1); $('#vo-text').value = voListe[voNr]; voVariantenZeigen(); voHervorheben(); geaendert(); vorschauHolen();
});
async function voWechselErlaubt() {
  return !voUngespeichert() || await frage('Nicht gespeichert', el('p', {}, 'Die Änderungen an dieser Vorlage sind noch nicht gespeichert. Verwerfen?'), 'Verwerfen');
}
$$('#s-vorlagen .reiter-knopf').forEach(k => k.addEventListener('click', async () => { if (await voWechselErlaubt()) vorlageZeigen(k.dataset.vorlage); }));
$$('.art-knopf').forEach(k => k.addEventListener('click', async () => {
  if (!await voWechselErlaubt()) return;
  for (const s of Object.keys(voEntwurf)) delete voEntwurf[s];   // Entwürfe gelten nur für die offene Meldungsart
  voArt = k.dataset.art; vorlageZeigen(voP);
}));
// Text an der Schreibmarke einfügen (Platzhalter, Emoji)
function voEinfuegen(t) {
  const f = $('#vo-text'), a = f.selectionStart ?? f.value.length, b = f.selectionEnd ?? a, r = einfuegen(f.value, a, b, t);
  f.value = r.text; f.focus(); f.setSelectionRange(r.anfang, r.ende); voEingabe();
}
function voFormat(art) {
  if (voP !== 'discord') return;
  const f = $('#vo-text'), r = formatieren(f.value, f.selectionStart, f.selectionEnd, art);
  f.value = r.text; f.focus(); f.setSelectionRange(r.anfang, r.ende); voEingabe();
}
$$('[data-format]').forEach(k => k.addEventListener('click', () => voFormat(k.dataset.format)));
$('#vo-text').addEventListener('keydown', e => {
  if (!(e.ctrlKey || e.metaKey) || e.altKey) return;
  const art = { b: 'fett', i: 'kursiv', u: 'unter' }[e.key.toLowerCase()];
  if (art && voP === 'discord') { e.preventDefault(); voFormat(art); }
});
$('#vo-ph-knopf').addEventListener('click', e => {
  e.stopPropagation(); const m = $('#vo-ph-menue'); m.hidden = !m.hidden; $('#vo-ph-knopf').setAttribute('aria-expanded', String(!m.hidden));
});
document.addEventListener('click', e => { if (!$('#vo-ph-menue').hidden && !e.target.closest('#vo-ph-menue')) { $('#vo-ph-menue').hidden = true; $('#vo-ph-knopf').setAttribute('aria-expanded', 'false'); } });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('#vo-ph-menue').hidden) { $('#vo-ph-menue').hidden = true; $('#vo-ph-knopf').focus(); } });
// Farbige Ebene hinter dem Textfeld: Platzhalter hinterlegt, unbekannte gelb
function voHervorheben() {
  const bekannt = E ? E.platzhalter.filter(x => voArt !== 'live' || !x.nur_video).map(x => x.name) : [];
  leeren($('#vo-hervor'), hervorhebenTeile($('#vo-text').value, bekannt).map(t => t.art === 'text' ? t.text : el('mark', { klasse: t.art }, t.text)), '\n ');
  $('#vo-hervor').scrollTop = $('#vo-text').scrollTop;
}
$('#vo-text').addEventListener('scroll', () => { $('#vo-hervor').scrollTop = $('#vo-text').scrollTop; });
function voEingabe() { voHervorheben(); vorschauBald(); }
function vorschauBald() { clearTimeout(voTimer); voTimer = setTimeout(vorschauHolen, 250); geaendert(); }
function geaendert() { const d = voUngespeichert(); meldung('#vo-meldung', d ? 'nicht gespeichert' : '', d ? 'fehler' : ''); voPunkte(); }
$('#vo-text').addEventListener('input', voEingabe);
// Nachgebauter Post einer Plattform (Vorlagen-Vorschau und „So würde gepostet“, 0.12.0).
// d = {text, ping, karte, werte, art, bildUrl, beispielbild, ohneBildWarn, ende}. Beispielbild = gekennzeichneter Platzhalter (echtes Bild erst beim Posten).
const ABSENDER = { discord: 'Webhook', x: '@du', facebook: 'Deine Seite', instagram: '@du' };
const KARTE_FUSS = { live: w => w.plattform ? `Live auf ${w.plattform}` : 'Live-Start', video: () => 'Neues Video', short: () => 'Neuer Short', premiere: () => 'Premiere' };
function postAnsicht(p, d) {
  const art = d.art || 'live', w = d.werte || {};
  const bild = d.bildUrl ? el('img', { src: d.bildUrl, alt: 'dein Bild' })
    : d.beispielbild ? el('div', { klasse: 'vorschau-beispielbild', role: 'img', 'aria-label': 'Beispielbild – das echte Vorschaubild kommt beim Posten' },
        el('span', { klasse: 'vorschau-marke' }, 'Beispielbild'), el('small', {}, 'Vorschaubild des Videos – das echte kommt beim Posten')) : null;
  const text = d.text ? textMitLinks(d.text, p === 'discord') : el('span', { klasse: 'gedimmt' }, '(leer)');
  if (p === 'discord' && d.karte && d.nachricht) return discordAnsicht(d.nachricht, { ping: d.ping, eigenes: d.bildUrl, ende: d.ende });
  const box = el('div', { klasse: 'vorschau ' + p });
  if (p === 'discord' && d.karte) {
    const titel = (w.titel || '').trim() || (art === 'live' ? `${w.kanal || 'Stream'} ist live` : ARTNAME[art]);
    leeren(box, el('div', { klasse: 'absender' }, ABSENDER[p]), d.ping && !d.ende ? el('span', { klasse: 'ping' }, '@Rolle') : null,
      el('div', { klasse: 'vorschau-karte' + (d.ende ? ' ende' : '') },
        el('div', { klasse: 'vk-titel' }, w.link ? el('a', { href: '#', title: w.link, onclick: e => e.preventDefault() }, titel) : titel),
        el('div', { klasse: 'vk-text' }, text),
        art === 'live' && (w.spiel || '').trim() ? el('div', { klasse: 'vk-feld' }, el('b', {}, 'Kategorie'), el('span', {}, w.spiel)) : null,
        bild, el('div', { klasse: 'vk-fuss' }, d.ende ? 'Stream beendet' : KARTE_FUSS[art](w))));
    return box;
  }
  leeren(box, el('div', { klasse: 'absender' }, ABSENDER[p]),
    p === 'instagram' ? bild || (d.ohneBildWarn ? el('p', { klasse: 'zustand warn' }, 'Ohne Bild postet Instagram nicht.') : null) : null,
    p === 'discord' && d.ping && !d.ende ? [el('span', { klasse: 'ping' }, '@Rolle'), '\n'] : null, text, p !== 'instagram' ? bild : null);
  return box;
}
function ansichtSetzen(box, neu) { box.className = neu.className; leeren(box, ...neu.childNodes); }
async function vorschauHolen() {
  const p = voP, art = voArt, karte = p === 'discord' && $('#vo-karte').checked && !!voEbDesign.haupt;
  const r = await versuch(() => api('vorschau', p, $('#vo-text').value, null, art, karte ? voEbDesign.haupt : null)); if (!r || p !== voP || art !== voArt) return;
  const bild = r.bild ? await api('bild', p) : null;
  ansichtSetzen($('#vo-vorschau'), postAnsicht(p, { text: r.text, ping: r.ping, karte, nachricht: r.nachricht, art, bildUrl: bild,
    beispielbild: art !== 'live' && p === 'instagram', ohneBildWarn: art === 'live' }));
  leeren($('#vo-embed-hinweise'), (karte && r.nachricht ? r.nachricht.hinweise : []).map(h => el('li', {}, h)));
  if (p === 'discord' && art === 'live') endeVorschau();
  const stufe = r.gekuerzt ? 'zu-lang' : zeichenStufe(r.laenge, r.max), b = $('#vo-balken');
  b.className = 'vo-balken ' + stufe; b.firstElementChild.style.width = (r.gekuerzt ? 100 : Math.min(100, Math.round(r.laenge / r.max * 100))) + '%';
  const z = $('#vo-zaehler'); z.textContent = `${r.laenge} / ${r.max} Zeichen` + (p === 'x' ? ' (wie X zählt: Link = 23)' : ''); z.classList.toggle('zu-lang', stufe === 'zu-lang');
  leeren($('#vo-hinweise'), r.hinweise.map(h => el('li', {}, h)),
    p === 'x' ? el('li', { klasse: 'kosten', style: 'list-style:none;margin-left:-1.2rem' }, `Kosten bei X: ca. ${r.kosten.toFixed(3).replace('.', ',')} $ (${r.kosten_art})`) : null);
}
$('#vo-speichern').addEventListener('click', () => versuch(async () => {
  voMerken(); const liste = variantenOrdnen(voListe), weitere = liste.slice(1);
  if (voArt === 'live') {
    const teil = { text: liste[0], varianten: weitere };
    if (voP === 'discord') { teil.rolle = $('#vo-rolle').value; teil.ping = $('#vo-ping').checked; teil.karte = $('#vo-karte').checked;
      teil.ende_aendern = $('#vo-ende-an').checked; teil.ende_text = $('#vo-ende-text').value;
      if (voEbGeaendert) { if (voEb) voEbDesign[voEbTab] = voEb.wert(); teil.nachricht = voEbDesign.haupt; teil.ende_nachricht = voEbDesign.ende; } }
    E = await api('einstellungen_speichern', { plattformen: { [voP]: teil } });
  } else {
    const teil = { texte: { [voP]: liste[0] }, varianten: { [voP]: weitere } };
    if (voP === 'discord') { teil.rolle = $('#vo-rolle').value; teil.ping = $('#vo-ping').checked; teil.karte = $('#vo-karte').checked;
      if (voEbGeaendert) { if (voEb) voEbDesign[voEbTab] = voEb.wert(); teil.nachricht = voEbDesign.haupt; } }
    E = await api('einstellungen_speichern', { meldungen: { [voArt]: teil } });
  }
  voEbGeaendert = false;
  voGespeicherteListe = voGespeichertFuer(voP); voListe = [...voGespeicherteListe]; voNr = Math.min(voNr, voListe.length - 1);
  $('#vo-text').value = voListe[voNr]; voVariantenZeigen(); voHervorheben(); voPunkte();
  meldung('#vo-meldung', 'Gespeichert', 'ok'); vorschauHolen();
}, '#vo-meldung'));
$('#vo-zuruecksetzen').addEventListener('click', () => {
  if (voP === 'discord') { const c = voArt !== 'live' ? E.meldungen[voArt] : E.plattformen.discord; voEbLaden(c, voArt !== 'live').then(() => { geaendert(); vorschauHolen(); }); }
  voListe = [...voGespeicherteListe]; voNr = Math.min(voNr, voListe.length - 1); $('#vo-text').value = voListe[voNr];
  voVariantenZeigen(); voHervorheben(); geaendert(); vorschauHolen();
});
$('#vo-emoji-knopf').addEventListener('click', e => {
  e.stopPropagation();
  if (!$('#emoji-auswahl') || $('#emoji-auswahl').hidden) emojiAuswahlOeffnen($('#vo-emoji-knopf'), {
    beimWaehlen: z => voEinfuegen(z), zuletzt: (E.emoji || {}).zuletzt || [], hautfarbe: (E.emoji || {}).hautfarbe || 0,
    merken: (zuletzt, hautfarbe) => versuch(async () => { E = await api('einstellungen_speichern', { emoji: { zuletzt, hautfarbe } }); }) });
  else emojiSchliessen();
});
$('#vo-kopieren-knopf').addEventListener('click', e => {
  e.stopPropagation(); const m = $('#vo-kopieren-menue');
  if (m.hidden) leeren(m, voPlattformen().filter(p => p !== voP).map(p => el('button', { klasse: 'menue-eintrag', 'data-kopieren': p,
    onclick: async () => { m.hidden = true; await voKopieren(p); } }, symbol(p), NAMEN[p])));
  m.hidden = !m.hidden; $('#vo-kopieren-knopf').setAttribute('aria-expanded', String(!m.hidden));
});
document.addEventListener('click', e => { if (!$('#vo-kopieren-menue').hidden && !e.target.closest('#vo-kopieren-menue')) $('#vo-kopieren-menue').hidden = true; });
async function voKopieren(ziel) {
  voMerken(); const liste = variantenOrdnen(voListe), n = liste.length;
  if (!await frage(`In ${NAMEN[ziel]} kopieren?`, el('p', {}, `${n === 1 ? 'Der Text' : `Alle ${n} Varianten`} dieser Vorlage ersetzen die Texte bei ${NAMEN[ziel]}. Gespeichert wird erst dort mit „Speichern“.`), 'Kopieren')) return;
  voEntwurf[voArt + ':' + ziel] = liste; voPunkte();
  meldung('#vo-meldung', `In ${NAMEN[ziel]} kopiert – dort prüfen und speichern`, 'ok');
}
$('#vo-ping').addEventListener('change', () => meldung('#vo-meldung', 'nicht gespeichert', 'fehler'));
$('#vo-karte').addEventListener('change', () => { $('#vo-embed-bereich').hidden = !$('#vo-karte').checked; meldung('#vo-meldung', 'nicht gespeichert', 'fehler'); vorschauHolen(); });
$('#vo-ende-an').addEventListener('change', () => { $('#vo-ende-text').disabled = !$('#vo-ende-an').checked; meldung('#vo-meldung', 'nicht gespeichert', 'fehler'); });
let endeTimer = null;
$('#vo-ende-text').addEventListener('input', () => { meldung('#vo-meldung', 'nicht gespeichert', 'fehler'); clearTimeout(endeTimer); endeTimer = setTimeout(endeVorschau, 250); });
async function endeVorschau() {
  const karte = $('#vo-karte').checked && !!voEbDesign.haupt;
  const en = karte ? (voEbDesign.ende || await versuch(() => api('embed_standard', 'live', true, voEbDesign.haupt))) : null;
  const r = await versuch(() => api('ende_vorschau', $('#vo-ende-text').value, en)); if (!r) return;
  const bild = karte && E.plattformen.discord.bild ? await versuch(() => api('bild', 'discord')) : null;
  ansichtSetzen($('#vo-ende-vorschau'), postAnsicht('discord', { text: r.text, karte, nachricht: r.nachricht, art: 'live', ende: true, bildUrl: bild }));
}
$('#vo-rolle').addEventListener('input', () => meldung('#vo-meldung', 'nicht gespeichert', 'fehler'));
async function bildZeigen() {
  const url = await versuch(() => api('bild', voP));
  const img = $('#vo-bild-mini'); img.hidden = !url; if (url) img.src = url;
  $('#vo-bild-text').textContent = url ? 'eigenes Bild' : 'kein Bild'; $('#vo-bild-weg').hidden = !url; $('#vo-bild-stand').textContent = url ? '· eigenes Bild' : '· kein Bild';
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

// Reiter Protokoll | Verlauf (0.12.0). Der Menüknopf und die Leiste unten öffnen immer das Protokoll.
function prReiter(r) {
  $$('[data-pr]').forEach(k => { const an = k.dataset.pr === r; k.classList.toggle('aktiv', an); k.setAttribute('aria-selected', an ? 'true' : 'false'); });
  $('#pr-teil-protokoll').hidden = r !== 'protokoll'; $('#pr-teil-verlauf').hidden = r !== 'verlauf';
  $('#pr-filter').hidden = $('#pr-ordner').hidden = r !== 'protokoll';
  if (r === 'protokoll') { const p = $('#pr-inhalt'); p.scrollTop = p.scrollHeight; } else verlaufLaden();
}
$$('[data-pr]').forEach(k => k.addEventListener('click', () => prReiter(k.dataset.pr)));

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
  $('#es-navigation').value = E.fenster.navigation || 'oben'; $('#es-thema').value = E.fenster.thema || 'system';
  $('#es-bn-fehler').checked = E.benachrichtigung.fehler; $('#es-bn-erfolg').checked = E.benachrichtigung.erfolg;
  if (TS) $('#es-tutorial').checked = !TS.aus;
  $('#es-autostart').checked = Z.autostart; $('#es-autostart').disabled = !Z.autostart_moeglich;
  $('#es-verknuepfung').disabled = !Z.verknuepfung_moeglich;
  $('#es-info').textContent = `Version ${Z.version} · Daten: ${Z.daten}${Z.portabel ? ' (portable Version)' : ''}` + (Z.tray ? '' : ' · Symbol neben der Uhr nicht verfügbar (pystray fehlt)')
    + (Z.testprofil ? ' · Testprofil: eigene Daten und Zugänge – Autostart, Desktop-Verknüpfung und Update-Installation sind hier gesperrt' : '');
}
$('#es-tutorial').addEventListener('change', () => tfMerken({ aus: !$('#es-tutorial').checked }));   // derselbe Wert wie „Tutorial ausblenden“
$('#es-speichern').addEventListener('click', () => versuch(async () => {
  E = await api('einstellungen_speichern', { wartezeit: $('#es-wartezeit').value, neustart_fenster: $('#es-neustart').value, spaet_max: $('#es-spaet').value,
    obs: { an: $('#es-obs-an').checked }, fenster: { in_leiste: $('#es-leiste').checked, navigation: $('#es-navigation').value, thema: $('#es-thema').value }, updates: { pruefen: $('#es-updates').checked },
    benachrichtigung: { fehler: $('#es-bn-fehler').checked, erfolg: $('#es-bn-erfolg').checked } });
  navigationSetzen(E.fenster); themaSetzen(E.fenster);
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
  await bereit; await zustandLaden(); await einrichtungFuellen(true); if (E) { navigationSetzen(E.fenster); themaSetzen(E.fenster); } await protokollHolen();
  TI = await versuch(() => api('tutorial_inhalt')); await tfLaden();
  const v = await versuch(() => api('versionen')); const neuVersion = v && v.neu && v.neu.length;
  // 0.15.0 Startlogik (Wunsch 36): nach einem Update nur „Versionen“, sonst entscheidet start_ziel (Willkommen, Assistent, Einrichtung, Übersicht)
  if (neuVersion) versionenOeffnen(v);
  else startZielAnwenden(await versuch(() => api('start_ziel')));
  setInterval(zustandLaden, 2000); setInterval(protokollHolen, 1000);
})();
