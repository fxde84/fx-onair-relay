/* Emoji-Auswahl der Vorlagen (FXDE84 Live-Posting)
   Daten: emoji-de.json (aus emojibase-data, Lizenz MIT, siehe LIZENZ-emojibase.txt) – wird erst beim ersten Öffnen geladen. */
let emojiCache = null, emojiLaeuft = null;

// Lädt die Emoji-Daten einmal ({gruppen, emojis}); bei Fehler null (die Auswahl zeigt dann eine Meldung).
async function emojiDaten() {
  if (emojiCache) return emojiCache;
  if (!emojiLaeuft) emojiLaeuft = fetch('emoji-de.json').then(r => r.ok ? r.json() : null).catch(() => null)
    .then(d => { emojiLaeuft = null; if (d && Array.isArray(d.emojis)) { for (const e of d.emojis) e._s = [e.n, ...(e.t || [])].map(emojiNorm); emojiCache = d; } return emojiCache; });
  return emojiLaeuft;
}
// Für die Suche: klein, Umlaute ausgeschrieben (ü = ue), damit „gluehbirne“ und „Glühbirne“ dasselbe finden.
function emojiNorm(s) {
  return String(s || '').toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').trim();
}
// Treffer: genauer Name zuerst, dann Name beginnt mit der Suche, dann Name enthält sie, dann Stichwörter.
function emojiSuchen(daten, suche) {
  const q = emojiNorm(suche); if (!q || !daten) return [];
  const stufen = [[], [], [], []];
  for (const e of daten.emojis) {
    const n = e._s ? e._s[0] : emojiNorm(e.n), t = e._s ? e._s.slice(1) : (e.t || []).map(emojiNorm);
    if (n === q) stufen[0].push(e); else if (n.startsWith(q)) stufen[1].push(e); else if (n.includes(q)) stufen[2].push(e); else if (t.some(x => x.includes(q))) stufen[3].push(e);
  }
  return stufen.flat();
}

// ----- Auswahlfenster -----
// emojiAuswahlOeffnen(anker, {beimWaehlen(z), zuletzt: [], hautfarbe: 0–5, merken(zuletzt, hautfarbe)})
// Fenster unter dem Anker: Suche, Gruppen („Zuletzt benutzt“ zuerst), Raster mit 9 Spalten, Hautfarbe. Klick fügt ein, Fenster bleibt offen.
const HAUT = ['✋', '✋🏻', '✋🏼', '✋🏽', '✋🏾', '✋🏿'], EMOJI_SPALTEN = 9, EMOJI_MAX = 180;
let emojiZustand = null;
function emojiEl(tag, attr, ...kinder) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attr || {})) { if (v == null || v === false) continue; if (k === 'klasse') e.className = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v); }
  for (const k of kinder.flat()) if (k != null) e.append(k);
  return e;
}
function emojiZeichen(e, haut) { return haut > 0 && e.h ? e.h[haut - 1] : e.z; }
function emojiFenster(anker) {
  let f = document.getElementById('emoji-auswahl');
  if (!f) {
    f = emojiEl('div', { id: 'emoji-auswahl', klasse: 'emoji-auswahl', role: 'dialog', 'aria-label': 'Emoji einfügen', hidden: true },
      emojiEl('input', { id: 'emoji-suche', type: 'search', placeholder: 'Suchen (z. B. feuer)', 'aria-label': 'Emoji suchen', autocomplete: 'off' }),
      emojiEl('div', { id: 'emoji-gruppen', klasse: 'emoji-gruppen', role: 'tablist', 'aria-label': 'Gruppen' }),
      emojiEl('p', { id: 'emoji-fehler', klasse: 'zustand warn klein', hidden: true }, 'Emojis konnten nicht geladen werden. Du kannst trotzdem weiterschreiben – oder Win + Punkt drücken.'),
      emojiEl('div', { id: 'emoji-raster', klasse: 'emoji-raster', role: 'grid' }),
      emojiEl('div', { id: 'emoji-haut', klasse: 'emoji-haut' }, emojiEl('span', { klasse: 'gedimmt klein' }, 'Hautfarbe'),
        HAUT.map((h, i) => emojiEl('button', { type: 'button', 'data-haut': i, title: ['Gelb', 'Hell', 'Mittelhell', 'Mittel', 'Mitteldunkel', 'Dunkel'][i] }, h))));
    f.querySelector('#emoji-suche').addEventListener('input', () => emojiZeichnen());
    f.querySelector('#emoji-haut').addEventListener('click', ev => {
      const k = ev.target.closest('[data-haut]'); if (!k || !emojiZustand) return;
      emojiZustand.hautfarbe = Number(k.dataset.haut); emojiZustand.merken(emojiZustand.zuletzt, emojiZustand.hautfarbe); emojiZeichnen();
    });
    f.querySelector('#emoji-raster').addEventListener('keydown', ev => {
      const knoepfe = [...f.querySelectorAll('.emoji-knopf')], i = knoepfe.indexOf(document.activeElement); if (i < 0) return;
      const ziel = { ArrowRight: i + 1, ArrowLeft: i - 1, ArrowDown: i + EMOJI_SPALTEN, ArrowUp: i - EMOJI_SPALTEN }[ev.key];
      if (ziel !== undefined) { ev.preventDefault(); const k = knoepfe[Math.max(0, Math.min(knoepfe.length - 1, ziel))]; if (k) k.focus(); }
    });
    document.addEventListener('click', ev => { if (!f.hidden && !f.contains(ev.target) && !(emojiZustand && emojiZustand.anker.contains(ev.target))) emojiSchliessen(); });
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && !f.hidden) { ev.stopPropagation(); emojiSchliessen(); } }, true);
  }
  if (f.parentElement !== anker.parentElement) anker.parentElement.append(f);
  return f;
}
function emojiSchliessen() {
  const f = document.getElementById('emoji-auswahl'); if (!f || f.hidden) return;
  f.hidden = true; if (emojiZustand) emojiZustand.anker.setAttribute('aria-expanded', 'false');
}
async function emojiAuswahlOeffnen(anker, opt) {
  const f = emojiFenster(anker);
  emojiZustand = { anker, beimWaehlen: opt.beimWaehlen, merken: opt.merken || (() => {}), zuletzt: [...(opt.zuletzt || [])], hautfarbe: opt.hautfarbe || 0,
    gruppe: (opt.zuletzt || []).length ? 'zuletzt' : 0 };
  f.hidden = false; anker.setAttribute('aria-expanded', 'true'); f.querySelector('#emoji-suche').value = '';
  const d = await emojiDaten();
  f.querySelector('#emoji-fehler').hidden = !!d; f.querySelector('#emoji-raster').hidden = !d; f.querySelector('#emoji-gruppen').hidden = !d;
  if (!d) return;
  if (!emojiZustand.namen) {
    emojiZustand.namen = new Map(); for (const e of d.emojis) { emojiZustand.namen.set(e.z, e.n); for (const h of e.h || []) emojiZustand.namen.set(h, e.n); }
  }
  emojiZeichnen(); f.querySelector('#emoji-suche').focus({ preventScroll: true });
}
function emojiZeichnen() {
  const f = document.getElementById('emoji-auswahl'), z = emojiZustand, d = emojiCache; if (!f || !z || !d) return;
  const namen = z.namen || new Map(d.emojis.map(e => [e.z, e.n])), suche = f.querySelector('#emoji-suche').value;
  const gruppen = f.querySelector('#emoji-gruppen');
  gruppen.replaceChildren(...[['zuletzt', '🕘', 'Zuletzt benutzt'], ...d.gruppen.map((g, i) => [i, (d.emojis.find(e => e.g === i) || {}).z || '•', g])].map(([id, zeichen, titel]) =>
    emojiEl('button', { type: 'button', klasse: 'emoji-gruppe' + (!suche && String(z.gruppe) === String(id) ? ' aktiv' : ''), 'data-gruppe': id, title: titel, 'aria-label': titel, role: 'tab',
      onclick: () => { z.gruppe = id; f.querySelector('#emoji-suche').value = ''; emojiZeichnen(); } }, zeichen)));
  let liste;
  if (suche.trim()) liste = emojiSuchen(d, suche).map(e => ({ z: emojiZeichen(e, z.hautfarbe), n: e.n }));
  else if (z.gruppe === 'zuletzt') liste = z.zuletzt.map(x => ({ z: x, n: namen.get(x) || x }));
  else liste = d.emojis.filter(e => e.g === Number(z.gruppe)).map(e => ({ z: emojiZeichen(e, z.hautfarbe), n: e.n }));
  const raster = f.querySelector('#emoji-raster');
  raster.replaceChildren(...(liste.length ? liste.slice(0, suche.trim() ? EMOJI_MAX : liste.length).map(e => emojiEl('button', { type: 'button', klasse: 'emoji-knopf', 'data-emoji': e.z, title: e.n, 'aria-label': e.n,
    onclick: () => { z.beimWaehlen(e.z); z.zuletzt = [e.z, ...z.zuletzt.filter(x => x !== e.z)].slice(0, 24); z.merken(z.zuletzt, z.hautfarbe); } }, e.z))
    : [emojiEl('p', { klasse: 'gedimmt klein emoji-leer' }, suche.trim() ? 'Nichts gefunden.' : 'Noch keine Emojis benutzt.')]));
  f.querySelectorAll('#emoji-haut [data-haut]').forEach(k => k.classList.toggle('aktiv', Number(k.dataset.haut) === z.hautfarbe));
}
