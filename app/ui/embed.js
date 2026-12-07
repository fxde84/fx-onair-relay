/* Embed-Nachrichten (0.13.0): sichtbarer Editor im Discord-Look und Anzeige einer fertig gebauten Discord-Nachricht.
   Das Design (Vorlage mit Platzhaltern) baut der Server (discord.nachricht_bauen) – die Vorschau zeigt genau das, was gesendet würde.
   Braucht aus app.js: el, leeren, symbol, textMitLinks. */
const EB_QUELLEN = [['keins', 'Kein Bild'], ['eigenes', 'Eigenes Bild'], ['vorschaubild', 'Vorschaubild des Videos'], ['url', 'Adresse (URL)']];
const EB_MAX = { embeds: 10, felder: 25, knoepfe: 5 };
function ebKopie(x) { return JSON.parse(JSON.stringify(x)); }
function ebBildLeer() { return { quelle: 'keins', url: '' }; }
function ebLeer() {
  return { farbe: '#65e1cd', autor: { name: '', url: '', bild: ebBildLeer() }, titel: '', url: '', beschreibung: '', felder: [],
    vorschaubild: ebBildLeer(), bild: ebBildLeer(), fuss: { text: '', bild: ebBildLeer() }, zeitstempel: false };
}

// Editor: box = Container, design = gespeichertes Design, opt = {video, aenderung()}. Rückgabe {wert(), setzen(design)}.
function embedEditor(box, design, opt) {
  let d = ebKopie(design);
  const melde = () => { if (opt.aenderung) opt.aenderung(); };
  const neu = () => { zeichnen(); melde(); };
  // Eingabefeld, das direkt in d schreibt (ohne neu zu zeichnen – die Schreibmarke bleibt)
  function feld(art, attr, wert, setzen) {
    const f = el(art, { ...attr, spellcheck: art === 'textarea' ? 'true' : 'false' });
    f.value = wert || ''; f.addEventListener('input', () => { setzen(f.value); melde(); }); return f;
  }
  function knopf(sym, titel, aktion, aus) {
    return el('button', { klasse: 'eb-werkzeug-knopf', type: 'button', title: titel, 'aria-label': titel, disabled: !!aus, onclick: aktion }, symbol(sym));
  }
  // Bildplatz: Auswahl der Quelle, bei „Adresse“ ein Feld dazu
  function bildWahl(b, titel, klasse) {
    const url = feld('input', { klasse: 'eb-url', placeholder: 'https://… (auch {platzhalter})', 'aria-label': titel + ': Adresse' }, b.url, v => { b.url = v; });
    url.hidden = b.quelle !== 'url';
    const wahl = el('select', { 'aria-label': titel, title: titel }, EB_QUELLEN.filter(([q]) => q !== 'vorschaubild' || opt.video).map(([q, t]) => el('option', { value: q }, t)));
    wahl.value = EB_QUELLEN.some(([q]) => q === b.quelle) && (b.quelle !== 'vorschaubild' || opt.video) ? b.quelle : 'keins';
    wahl.addEventListener('change', () => { b.quelle = wahl.value; url.hidden = b.quelle !== 'url'; box.querySelectorAll('.eb-bildwahl').forEach(ebBildStand); melde(); });
    const k = el('div', { klasse: 'eb-bildwahl ' + klasse, 'data-quelle': b.quelle }, el('span', { klasse: 'eb-bild-symbol' }, symbol('bild')), el('span', { klasse: 'eb-bild-titel' }, titel), wahl, url);
    k._b = b; return k;
  }
  function embedKarte(e, i) {
    const n = d.embeds.length;
    const farbe = el('input', { type: 'color', klasse: 'eb-farbe', title: 'Farbe der Leiste', 'aria-label': `Embed ${i + 1}: Farbe` });
    farbe.value = /^#[0-9a-f]{6}$/i.test(e.farbe) ? e.farbe : '#1e1f22';
    const karte = el('div', { klasse: 'eb-embed', 'data-embed': i });
    karte.style.borderLeftColor = farbe.value;
    farbe.addEventListener('input', () => { e.farbe = farbe.value; karte.style.borderLeftColor = farbe.value; melde(); });
    const felder = el('div', { klasse: 'eb-felder' }, e.felder.map((f, j) => el('div', { klasse: 'eb-feld', 'data-feld': j },
      feld('input', { klasse: 'eb-feld-name', placeholder: `Feld ${j + 1}: Name`, 'aria-label': `Feld ${j + 1}: Name` }, f.name, v => { f.name = v; }),
      el('label', { klasse: 'eb-klein', title: 'Mehrere Felder nebeneinander' }, (() => { const c = el('input', { type: 'checkbox' }); c.checked = !!f.inline;
        c.addEventListener('change', () => { f.inline = c.checked; melde(); }); return c; })(), ' nebeneinander'),
      knopf('muell', `Feld ${j + 1} löschen`, () => { e.felder.splice(j, 1); neu(); }),
      feld('textarea', { klasse: 'eb-feld-wert', rows: 1, placeholder: 'Wert (leer = Feld fällt weg)', 'aria-label': `Feld ${j + 1}: Wert` }, f.wert, v => { f.wert = v; }))));
    leeren(karte,
      el('div', { klasse: 'eb-werkzeug' }, farbe,
        knopf('hoch', 'Embed nach oben', () => { [d.embeds[i - 1], d.embeds[i]] = [d.embeds[i], d.embeds[i - 1]]; neu(); }, i === 0),
        knopf('runter', 'Embed nach unten', () => { [d.embeds[i + 1], d.embeds[i]] = [d.embeds[i], d.embeds[i + 1]]; neu(); }, i === n - 1),
        knopf('kopieren', 'Embed kopieren', () => { d.embeds.splice(i + 1, 0, ebKopie(e)); neu(); }, n >= EB_MAX.embeds),
        knopf('muell', 'Embed löschen', () => { d.embeds.splice(i, 1); neu(); })),
      el('div', { klasse: 'eb-inhalt' },
        el('div', { klasse: 'eb-links' },
          el('div', { klasse: 'eb-zeile eb-autor' }, bildWahl(e.autor.bild, 'Autor-Bild', 'klein'),
            feld('input', { klasse: 'eb-autor-name', placeholder: 'Autor (Kopfzeile)', 'aria-label': 'Autor' }, e.autor.name, v => { e.autor.name = v; }),
            feld('input', { klasse: 'eb-autor-url', placeholder: 'Autor-Link', 'aria-label': 'Autor-Link' }, e.autor.url, v => { e.autor.url = v; })),
          el('div', { klasse: 'eb-zeile' },
            feld('input', { klasse: 'eb-titel', placeholder: 'Titel', 'aria-label': 'Titel' }, e.titel, v => { e.titel = v; }),
            feld('input', { klasse: 'eb-titel-url', placeholder: 'Titel-Link', 'aria-label': 'Titel-Link' }, e.url, v => { e.url = v; })),
          feld('textarea', { klasse: 'eb-beschreibung', rows: 3, placeholder: 'Beschreibung – {text} = deine Textvariante', 'aria-label': 'Beschreibung' }, e.beschreibung, v => { e.beschreibung = v; }),
          felder,
          el('button', { klasse: 'knopf-text eb-plus', type: 'button', disabled: e.felder.length >= EB_MAX.felder, onclick: () => { e.felder.push({ name: '', wert: '', inline: true }); neu(); } }, '+ Neues Feld'),
          bildWahl(e.bild, 'Großes Bild', 'gross'),
          el('div', { klasse: 'eb-zeile eb-fuss' }, bildWahl(e.fuss.bild, 'Fußzeilen-Bild', 'klein'),
            feld('input', { klasse: 'eb-fuss-text', placeholder: 'Fußzeile', 'aria-label': 'Fußzeile' }, e.fuss.text, v => { e.fuss.text = v; }),
            el('label', { klasse: 'eb-klein' }, (() => { const c = el('input', { type: 'checkbox', klasse: 'eb-zeitstempel' }); c.checked = !!e.zeitstempel;
              c.addEventListener('change', () => { e.zeitstempel = c.checked; melde(); }); return c; })(), ' Zeitstempel'))),
        el('div', { klasse: 'eb-rechts' }, bildWahl(e.vorschaubild, 'Vorschaubild', 'mittel'))));
    return karte;
  }
  function zeichnen() {
    leeren(box,
      el('div', { klasse: 'eb-absender' }, el('span', { klasse: 'eb-avatar', 'aria-hidden': 'true' }, symbol('bild')),
        el('div', { klasse: 'eb-absender-felder' },
          feld('input', { klasse: 'eb-name', placeholder: 'Absender-Name (leer = Name des Webhooks)', 'aria-label': 'Absender-Name' }, d.name, v => { d.name = v; }),
          feld('input', { klasse: 'eb-avatar-url', placeholder: 'Absender-Bild: Adresse (optional)', 'aria-label': 'Absender-Bild (Adresse)' }, d.avatar, v => { d.avatar = v; }))),
      feld('textarea', { klasse: 'eb-nachricht', rows: 2, placeholder: 'Text über den Embeds (optional) – der Rollen-Ping steht davor', 'aria-label': 'Text über den Embeds' }, d.inhalt, v => { d.inhalt = v; }),
      d.embeds.map(embedKarte),
      el('div', { klasse: 'eb-leiste' },
        el('button', { klasse: 'knopf knopf-rand klein', id: 'eb-embed-neu', type: 'button', disabled: d.embeds.length >= EB_MAX.embeds, onclick: () => { d.embeds.push(ebLeer()); neu(); } }, '+ Embed hinzufügen'),
        el('button', { klasse: 'knopf knopf-rand klein', id: 'eb-knopf-neu', type: 'button', disabled: d.knoepfe.length >= EB_MAX.knoepfe, onclick: () => { d.knoepfe.push({ text: '', url: '{link}' }); neu(); } }, '+ Link-Button hinzufügen'),
        el('span', { klasse: 'gedimmt klein' }, `${d.embeds.length} von ${EB_MAX.embeds} Embeds · ${d.knoepfe.length} von ${EB_MAX.knoepfe} Buttons`)),
      d.knoepfe.length ? el('div', { klasse: 'eb-knoepfe' }, d.knoepfe.map((k, i) => el('div', { klasse: 'eb-zeile eb-knopf', 'data-knopf': i }, symbol('link'),
        feld('input', { klasse: 'eb-knopf-text', placeholder: 'Beschriftung', 'aria-label': `Button ${i + 1}: Beschriftung` }, k.text, v => { k.text = v; }),
        feld('input', { klasse: 'eb-knopf-url', placeholder: 'https://… oder {link}', 'aria-label': `Button ${i + 1}: Adresse` }, k.url, v => { k.url = v; }),
        knopf('muell', `Button ${i + 1} löschen`, () => { d.knoepfe.splice(i, 1); neu(); })))) : null);
    box.querySelectorAll('.eb-bildwahl').forEach(ebBildStand);
  }
  zeichnen();
  return { wert: () => ebKopie(d), setzen: n => { d = ebKopie(n); zeichnen(); } };
}
function ebBildStand(k) { if (k._b) k.dataset.quelle = k._b.quelle; }

// Fertig gebaute Discord-Nachricht anzeigen (nb aus nachricht_bauen mit vorschau=True).
// o = {ping, eigenes (data-URL des eigenen Bildes oder null), ende}. Bilder von Adressen lädt die Vorschau nicht (offline, keine Fremdanfragen).
function discordAnsicht(nb, o) {
  o = o || {};
  const platz = (marke, klein) => el('div', { klasse: 'vorschau-beispielbild' + (klein ? ' klein' : ''), role: 'img', 'aria-label': marke }, el('span', { klasse: 'vorschau-marke' }, marke),
    marke === 'Beispielbild' && !klein ? el('small', {}, 'Vorschaubild des Videos – das echte kommt beim Posten') : null);
  function bild(u, klasse, klein) {
    if (!u) return null;
    if (u === 'lp:vorschaubild') return platz('Beispielbild', klein);
    if (u === 'lp:eigenes') return o.eigenes ? el('img', { src: o.eigenes, alt: 'dein Bild', klasse }) : platz('Eigenes Bild fehlt', klein);
    let host = u; try { host = new URL(u).host; } catch (e) { /* bleibt */ }
    return el('div', { klasse: 'vorschau-beispielbild adresse' + (klein ? ' klein' : ''), role: 'img', 'aria-label': 'Bild von ' + host, title: u },
      el('span', { klasse: 'vorschau-marke' }, klein ? 'URL' : 'Bild von Adresse'), klein ? null : el('small', {}, host));
  }
  const zeit = new Date().toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
  const box = el('div', { klasse: 'vorschau discord' + (o.ende ? ' ende' : '') });
  const kopf = el('div', { klasse: 'absender' }, nb.username || 'Webhook', el('span', { klasse: 'vk-app' }, 'APP'));
  const inhalt = (o.ping && !o.ende) || nb.inhalt ? el('div', { klasse: 'vk-inhalt' }, o.ping && !o.ende ? el('span', { klasse: 'ping' }, '@Rolle') : null,
    o.ping && !o.ende && nb.inhalt ? '\n' : null, nb.inhalt ? textMitLinks(nb.inhalt, true) : null) : null;
  const embeds = (nb.embeds || []).map(k => {
    const karte = el('div', { klasse: 'vorschau-karte' + (o.ende ? ' ende' : '') });
    if (k.color !== undefined) karte.style.borderLeftColor = '#' + Number(k.color).toString(16).padStart(6, '0');
    const fuss = [k.footer && k.footer.text, k.timestamp ? 'Heute um ' + zeit : null].filter(Boolean).join(' • ');
    leeren(karte, el('div', { klasse: 'vk-haupt' },
      k.author ? el('div', { klasse: 'vk-autor' }, k.author.icon_url ? bild(k.author.icon_url, 'vk-icon', true) : null,
        k.author.url ? el('a', { href: '#', title: k.author.url, onclick: e => e.preventDefault() }, k.author.name) : k.author.name) : null,
      k.title ? el('div', { klasse: 'vk-titel' }, k.url ? el('a', { href: '#', title: k.url, onclick: e => e.preventDefault() }, k.title) : k.title) : null,
      k.description ? el('div', { klasse: 'vk-text' }, textMitLinks(k.description, true)) : null,
      k.fields ? el('div', { klasse: 'vk-felder' }, k.fields.map(f => el('div', { klasse: 'vk-feld' + (f.inline ? ' inline' : '') },
        el('b', {}, f.name === '​' ? '' : f.name), el('span', {}, textMitLinks(f.value, true))))) : null,
      k.image ? bild(k.image.url, 'vk-bild') : null,
      fuss ? el('div', { klasse: 'vk-fuss' }, k.footer && k.footer.icon_url ? bild(k.footer.icon_url, 'vk-icon', true) : null, fuss) : null),
      k.thumbnail ? el('div', { klasse: 'vk-thumb' }, bild(k.thumbnail.url, 'vk-thumb-bild', true)) : null);
    return karte;
  });
  const knoepfe = (nb.components || []).flatMap(r => r.components || []);
  leeren(box, kopf, inhalt, embeds, knoepfe.length ? el('div', { klasse: 'vk-knoepfe' }, knoepfe.map(b => el('span', { klasse: 'vk-knopf', title: b.url }, b.label, symbol('link')))) : null);
  return box;
}
