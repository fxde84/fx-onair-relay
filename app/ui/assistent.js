/* Willkommen und Einstiegs-Assistent (0.15.0, Wunsch 36) – ersetzt das Pop-up „Ein paar Fragen vorab“.
   Texte: app/tutorial/willkommen.md und die Fragen mit „wann: start“ aus einstieg.md (über tutorial_inhalt → TI).
   Seiten: [Willkommen] → je Start-Frage eine Seite (Karten = echte Radio-/Checkbox-Felder) → „Dein Setup“.
   Wird vor app.js geladen und nutzt dessen Helfer ($, el, leeren, md, api, versuch, tfMerken, zeigeSeite …) erst beim Aufruf.
   Esc tut hier bewusst nichts: Schließen nur über „Überspringen“/„Abbrechen“, damit keine Auswahl verloren geht. */
const AS = { seiten: [], i: 0, a: {}, aendern: false, nie: false, plan: null };

// willkommen: erste Seite Willkommen (nur beim ersten Start); nie: Link „Nicht mehr anzeigen“ (späterer Start nach „Überspringen“);
// aendern: über „Plattform hinzufügen“ – vorbelegt, Schließen ändert nichts.
function asOeffnen({ willkommen = false, nie = false, aendern = false } = {}) {
  if (!TI || !TS) return;
  if (typeof lbZu === 'function') lbZu();
  AS.a = JSON.parse(JSON.stringify(TS.start_fertig ? TS.antworten : TS.vorbelegung || {}));
  AS.aendern = aendern; AS.nie = nie && !aendern; AS.plan = null; AS.mitWillkommen = willkommen;
  asSeitenBauen(); AS.i = 0;
  $('#assistent').hidden = false; asZeichnen();
}
function asSeitenBauen() {
  AS.seiten = [...(AS.mitWillkommen ? ['willkommen'] : []), ...startFragen(AS.a).map(f => 'frage-' + f.id), 'setup'];
}
function asZu() { $('#assistent').hidden = true; }
function asLogo() { return 'marke/' + (document.documentElement.dataset.modus === 'hell' ? 'logo-hell.png' : 'logo-dunkel.png'); }
new MutationObserver(() => { const l = document.getElementById('as-logo'); if (l) l.src = asLogo(); })
  .observe(document.documentElement, { attributes: true, attributeFilter: ['data-modus'] });

// ?-Knopf mit aufklappbarer Hilfe (auch für die späteren Fragen im Tutorial). id nur im Assistenten (eindeutig).
function hilfeKnopf(text, id) {
  const box = el('div', { klasse: 'as-hilfe tf-text', id: id || null, hidden: true }, md(text));
  const knopf = el('button', { type: 'button', klasse: 'as-hilfe-knopf', id: id ? id + '-knopf' : null, 'aria-expanded': 'false',
    'aria-label': 'Hilfe zu dieser Frage', title: 'Hilfe', onclick: () => {
      const auf = knopf.getAttribute('aria-expanded') !== 'true'; knopf.setAttribute('aria-expanded', String(auf)); box.hidden = !auf; } });
  if (id) knopf.setAttribute('aria-controls', id);
  const sy = symbol('help'); knopf.append(sy || '?');
  return [knopf, box];
}

function asSeite() { return AS.seiten[AS.i]; }
function asFrage() { const s = asSeite(); return s && s.startsWith('frage-') ? tfFrage(s.slice(6)) : null; }
function asBeantwortet(f) { const w = AS.a[f.id]; return f.art === 'mehrfach' ? Array.isArray(w) && w.length > 0 : !!w; }
function asName(f, id) { const x = f.antworten.find(([k]) => k === id); return x ? x[1] : id; }

function asZeichnen() {
  const s = asSeite(), box = $('#assistent');
  box.dataset.seite = s;
  leeren($('#as-punkte'), AS.seiten.map((_, i) => el('span', { klasse: i === AS.i ? 'aktiv' : i < AS.i ? 'fertig' : '', 'aria-hidden': 'true' })));
  $('#as-punkte').setAttribute('aria-label', `Seite ${AS.i + 1} von ${AS.seiten.length}`);
  const inhalt = s === 'willkommen' ? asWillkommen() : s === 'setup' ? asSetup() : asFrageSeite(asFrage());
  leeren($('#as-inhalt'), inhalt);
  $('#as-zurueck').hidden = AS.i === 0 || AS.seiten[AS.i - 1] === 'willkommen';
  $('#as-weiter').hidden = s === 'willkommen' || s === 'setup';
  $('#as-los').hidden = s !== 'setup';
  $('#as-start').hidden = s !== 'willkommen';
  $('#as-spaeter-text').hidden = s !== 'willkommen';
  if (TI.ueberspringen_hinweis) $('#as-spaeter-text').textContent = TI.ueberspringen_hinweis;   // 0.18.0: Text aus willkommen.md
  $('#as-ueberspringen').textContent = AS.aendern ? 'Abbrechen' : 'Überspringen';
  $('#as-nie').hidden = !AS.nie;
  $('#as-inhalt').scrollTop = 0;
  asAktualisieren();
  const fokus = s === 'willkommen' ? $('#as-start') : s === 'setup' ? $('#as-los') : $('#as-inhalt input:checked') || $('#as-inhalt input');
  if (fokus) fokus.focus({ preventScroll: true });
}

function asWillkommen() {
  const w = TI.willkommen;
  return el('div', { klasse: 'as-willkommen' },
    el('img', { id: 'as-logo', klasse: 'as-logo', src: asLogo(), alt: 'FX OnAir Relay' }),
    el('h2', { id: 'as-titel' }, w.titel), el('p', { klasse: 'as-unterzeile' }, w.unterzeile),
    el('div', { klasse: 'tf-text as-text' }, md(w.text)),
    el('div', { klasse: 'as-kacheln' }, w.kacheln.map(([sy, titel, satz]) => el('div', { klasse: 'as-kachel' },
      el('span', { klasse: 'as-kachel-symbol' }, symbol(sy)), el('strong', {}, titel), el('span', { klasse: 'gedimmt klein' }, satz)))),
    el('div', { klasse: 'tf-text gedimmt klein as-hinweis-klein' }, md(w.hinweis)));
}

function asFrageSeite(f) {
  const mehr = f.art === 'mehrfach', name = 'as-f-' + f.id;
  const [knopf, hilfe] = f.hilfe ? hilfeKnopf(f.hilfe, 'as-hilfe') : [null, null];
  const karten = f.antworten.map(([id, text]) => {
    const [sy, unter] = f.karten[id] || ['', ''];
    const wert = AS.a[f.id], an = mehr ? Array.isArray(wert) && wert.includes(id) : wert === id;
    const inp = el('input', { type: mehr ? 'checkbox' : 'radio', name, value: id, checked: an, klasse: 'as-karte-feld',
      onchange: () => asWaehlen(f, id, inp.checked),
      onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); if (mehr) inp.checked = !inp.checked; else inp.checked = true; asWaehlen(f, id, inp.checked); } } });
    return el('label', { klasse: 'as-karte' + (an ? ' gewaehlt' : ''), 'data-antwort': id }, inp,
      el('span', { klasse: 'as-karte-symbol' }, (sy && symbol(sy)) || null),
      el('span', { klasse: 'as-karte-text' }, el('span', { klasse: 'as-karte-name' }, text), unter ? el('span', { klasse: 'as-karte-unter' }, unter) : null),
      el('span', { klasse: 'as-karte-marke', 'aria-hidden': 'true' }, symbol('haken')));
  });
  return el('div', { 'data-frage': f.id },
    el('div', { klasse: 'as-kopf' }, el('h2', { id: 'as-titel' }, f.text), knopf), hilfe,
    f.erklaerung ? el('p', { klasse: 'gedimmt as-erklaerung' }, f.erklaerung) : null,
    el('div', { klasse: 'as-karten', role: mehr ? 'group' : 'radiogroup', 'aria-labelledby': 'as-titel' }, karten),
    el('div', { klasse: 'as-hinweise', id: 'as-hinweise', 'aria-live': 'polite' }));
}
function asWaehlen(f, id, an) {
  if (f.art === 'mehrfach') {
    const l = new Set(AS.a[f.id] || []); if (an) l.add(id); else l.delete(id);
    AS.a[f.id] = f.antworten.map(([k]) => k).filter(k => l.has(k));
  } else if (an) AS.a[f.id] = id;
  const vorher = AS.seiten.join(); asSeitenBauen();
  if (AS.seiten.join() !== vorher) { AS.i = Math.min(AS.seiten.indexOf('frage-' + f.id), AS.seiten.length - 1); asZeichnen(); return; }
  asAktualisieren();
}
// Markierung, Hinweise der gewählten Antworten und „Weiter“ – ohne neu zu zeichnen (Fokus bleibt auf der Karte)
function asAktualisieren() {
  const f = asFrage();
  if (!f) { $('#as-fehlt').textContent = ''; return; }
  const gewaehlt = f.art === 'mehrfach' ? AS.a[f.id] || [] : AS.a[f.id] ? [AS.a[f.id]] : [];
  $$('#as-inhalt .as-karte').forEach(k => { const an = gewaehlt.includes(k.dataset.antwort); k.classList.toggle('gewaehlt', an); k.querySelector('input').checked = an; });
  leeren($('#as-hinweise'), gewaehlt.filter(id => f.hinweise[id]).map(id => el('div', { klasse: 'tf-hinweis as-hinweis', 'data-hinweis': id }, md(f.hinweise[id]))));
  const ok = asBeantwortet(f);
  $('#as-weiter').disabled = !ok;
  $('#as-fehlt').textContent = ok ? '' : f.art === 'mehrfach' ? 'Wähle mindestens eine Antwort, dann geht es weiter.' : 'Wähle eine Antwort, dann geht es weiter.';
}

// 0.18.0: Hat ein Baustein noch unbeantwortete Fragen (wann: <baustein>, wie sichtbare_fragen()), kann seine Schrittzahl noch sinken → „bis zu“.
function asOffeneFragen(bid, a) {
  const bekannt = {}, offen = [];
  for (const f of TI.fragen) {
    if (f.zeigen_wenn && !bedErfuellt(f.zeigen_wenn, bekannt)) continue;
    const w = a[f.id], da = Array.isArray(w) ? w.length > 0 : !!w;
    if (da) bekannt[f.id] = w; else if (f.wann.includes(bid)) offen.push(f.id);
  }
  return offen;
}
function asSetup() {
  const fp = tfFrage('programm'), fs = tfFrage('streamen'), fo = tfFrage('posten');
  const pl = (AS.a.streamen || []).map(id => asName(fs, id));
  const posten = AS.a.posten || [], ohneFb = posten.includes('instagram') && !posten.includes('facebook');
  const alle = { ...(TS.antworten || {}), ...AS.a };   // spätere Antworten (Meta …) gelten weiter, wie in api.tutorial_plan
  const setup = ((TI.setup || {}).programm || {})[AS.a.programm];   // 0.18.0: Text aus „### Setup“ in einstieg.md, sonst der Antwortname
  const ziele = posten.map(id => id === 'instagram' && ohneFb ? asName(fo, id) + ' (mit Facebook)' : asName(fo, id));
  const liste = el('ul', { klasse: 'as-bausteine', id: 'as-bausteine' }, el('li', { klasse: 'gedimmt' }, 'Wird berechnet …'));
  const fehler = el('p', { klasse: 'ergebnis fehler', id: 'as-setup-fehler' });
  versuch(async () => {
    try { AS.plan = await api('tutorial_plan', AS.a); } catch (e) { fehler.textContent = e.message; leeren(liste); return; }
    leeren(liste, AS.plan.map(p => el('li', { 'data-baustein': p.id, 'data-schritte': String(p.schritte) },
      el('span', { klasse: 'as-b-symbol' }, symbol(KARTE_SYMBOL[p.id === 'kanal' ? 'stream' : p.id] || p.id)),
      el('span', { klasse: 'as-b-titel' }, p.titel), el('span', { klasse: 'as-zahl' }, (asOffeneFragen(p.id, alle).length ? 'bis zu ' : '') + (p.schritte === 1 ? '1 Schritt' : `${p.schritte} Schritte`)))));
  });
  return el('div', { klasse: 'as-setup' }, el('h2', { id: 'as-titel' }, 'Dein Setup'),
    el('p', { id: 'as-setup-live' }, el('strong', {}, 'Live-Erkennung: '), [setup || (fp ? asName(fp, AS.a.programm) : ''), pl.join(', ')].filter(Boolean).join(' · ')),
    el('p', { id: 'as-setup-posten' }, el('strong', {}, 'Ankündigen auf: '), ziele.join(', ')),
    liste, el('div', { klasse: 'tf-text gedimmt', id: 'as-plan' }, md(TI.plan)), fehler);
}

async function asLos() {
  const s = await versuch(() => api('tutorial_antworten', AS.a, 'start'), '#as-setup-fehler'); if (!s) return;
  TS = s; await zustandLaden();   // 0.21.3: Programm-Wahl hängt an der Antwort – Zustand sofort holen, nicht erst beim nächsten Abruf
  const erster = (s.plan.find(p => p.status !== 'fertig') || s.plan[0] || {}).id;
  await tfMerken({ willkommen_gesehen: true, uebersprungen: false, ...(erster ? { aktiv: erster } : {}) });
  asZu(); tfFrueh = null; zeigeSeite('einrichtung');
}
async function asUeberspringen() {
  asZu();
  if (AS.aendern) return;
  await tfMerken({ willkommen_gesehen: true, uebersprungen: !TS.start_fertig });
  zeigeSeite('uebersicht');
}
async function asNie() {
  asZu(); await tfMerken({ willkommen_gesehen: true, aus: true }); zeigeSeite('uebersicht');
}
function asWeiter() { const f = asFrage(); if (f && !asBeantwortet(f)) return; if (AS.i < AS.seiten.length - 1) { AS.i++; asZeichnen(); } }
function asZurueck() { if (AS.i > 0 && AS.seiten[AS.i - 1] !== 'willkommen') { AS.i--; asZeichnen(); } }
function asStart() { AS.i = 1; asZeichnen(); }

// Beim Start (nach api('start_ziel')): wohin? Den Update-Start behandelt app.js vorher (dann gar nichts weiter).
function startZielAnwenden(z) {
  if (!z) return;
  if (z.ziel === 'willkommen') asOeffnen({ willkommen: true });
  else if (z.ziel === 'assistent') asOeffnen({ nie: true });
  else if (z.ziel === 'einrichtung') zeigeSeite('einrichtung');
}

// Feste Knöpfe des Fensters (index.html #assistent). Skripte laden mit „defer“, das Dokument ist hier schon da.
for (const [id, f] of [['as-weiter', asWeiter], ['as-zurueck', asZurueck], ['as-los', asLos], ['as-start', asStart],
  ['as-ueberspringen', asUeberspringen], ['as-nie', asNie]]) document.getElementById(id).addEventListener('click', f);
