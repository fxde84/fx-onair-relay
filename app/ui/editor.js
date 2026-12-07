/* Editor der Vorlagen – reine Textfunktionen (FXDE84 Live-Posting). Alle Positionen wie beim Textfeld (selectionStart/-End). */

// Text s an der Schreibmarke einfügen (ersetzt eine Markierung); Schreibmarke danach hinter s.
function einfuegen(text, anfang, ende, s) {
  const t = text.slice(0, anfang) + s + text.slice(ende), p = anfang + s.length;
  return { text: t, anfang: p, ende: p };
}

// Discord-Formatierung. Mit Markierung: umschließen (oder, wenn schon umschlossen, entfernen); ohne: Zeichen einfügen, Schreibmarke dazwischen.
const MARKEN = { fett: '**', kursiv: '*', unter: '__', durch: '~~', spoiler: '||' };
function formatieren(text, anfang, ende, art) {
  if (art === 'zitat') return zitat(text, anfang, ende);
  const m = MARKEN[art]; if (!m) return { text, anfang, ende };
  const n = m.length, vor = text.slice(anfang - n, anfang), nach = text.slice(ende, ende + n);
  // kursiv nicht mit den Sternen von fett verwechseln (**wort** ist kein *wort*)
  const teilVonFett = art === 'kursiv' && text[anfang - 2] === '*' && text[ende + 1] === '*';
  if (anfang < ende && vor === m && nach === m && !teilVonFett)
    return { text: text.slice(0, anfang - n) + text.slice(anfang, ende) + text.slice(ende + n), anfang: anfang - n, ende: ende - n };
  return { text: text.slice(0, anfang) + m + text.slice(anfang, ende) + m + text.slice(ende), anfang: anfang + n, ende: ende + n };
}
// Zitat: jede berührte Zeile bekommt „> “; haben schon alle eins, wird es entfernt. Die Markierung umfasst danach die Zeilen.
function zitat(text, anfang, ende) {
  const za = text.lastIndexOf('\n', anfang - 1) + 1;
  let ze = text.indexOf('\n', ende > anfang && text[ende - 1] === '\n' ? ende - 1 : ende); if (ze < 0) ze = text.length;
  const zeilen = text.slice(za, ze).split('\n'), alle = zeilen.every(z => z.startsWith('> '));
  const block = zeilen.map(z => alle ? z.slice(2) : z.startsWith('> ') ? z : '> ' + z).join('\n');
  return { text: text.slice(0, za) + block + text.slice(ze), anfang: za, ende: za + block.length };
}

// Teile für die farbige Ebene hinter dem Textfeld: normaler Text, bekannter Platzhalter (ph) oder unbekannter (fremd).
function hervorhebenTeile(text, bekannte) {
  const teile = [], re = /\{(\w+)\}/g; let pos = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > pos) teile.push({ art: 'text', text: text.slice(pos, m.index) });
    teile.push({ art: bekannte.includes(m[1]) ? 'ph' : 'fremd', text: m[0] }); pos = m.index + m[0].length;
  }
  if (pos < text.length) teile.push({ art: 'text', text: text.slice(pos) });
  return teile;
}

// Farbe des Zeichenbalkens: ok, ab 90 % warn, über dem Limit zu-lang.
function zeichenStufe(laenge, max) { return laenge > max ? 'zu-lang' : laenge >= 0.9 * max ? 'warn' : 'ok'; }

// Varianten vor dem Speichern: leere entfernen, höchstens 5, mindestens eine (leere) Variante.
function variantenOrdnen(liste) {
  const v = (liste || []).filter(t => typeof t === 'string' && t.trim()).slice(0, 5);
  return v.length ? v : [''];
}
