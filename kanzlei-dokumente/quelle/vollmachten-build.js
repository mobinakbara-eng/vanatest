// Vollmachten im Stil der Website: Logo, Libre Baskerville (eingebettet), Bronze-Akzente, feine Linien.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle,
  AlignmentType, Header, Footer, LevelFormat, TabStopType, VerticalAlign, CharacterSet,
} = require('docx');

const D = __dirname;
const FONT = 'Libre Baskerville';
const INK = '1C1A18', INK2 = '57534D', INK3 = '8F8A83', BRONZE = '6B4A2C', BRONZE2 = '9A7048', HAIR = 'D2CEC8';
const PT = (n) => n * 2;                     // halbe Punkte
const logo = fs.readFileSync(path.join(D, 'img/logo.png'));

// A4, Ränder 2,2 cm links/rechts
const PAGE_W = 11906, MARGIN = 1247, CONTENT = PAGE_W - 2 * MARGIN;

const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const noBorders = { top: none, bottom: none, left: none, right: none };

const nb = (t) => t.replace(/(§§?|Abs\.|Nr\.|z\.B\.) /g, '$1\u00A0');
const run = (text, o = {}) => new TextRun({ text: nb(text), font: FONT, size: PT(o.size || 10), color: o.color || INK, bold: o.bold, italics: o.italics, characterSpacing: o.spacing });
const para = (children, o = {}) => new Paragraph({
  children: Array.isArray(children) ? children : [children],
  alignment: o.align || AlignmentType.LEFT,
  spacing: { before: o.before ?? 0, after: o.after ?? 120, line: o.line || 300 },
  indent: o.indent, keepNext: o.keepNext, keepLines: true,
  border: o.border, numbering: o.numbering, tabStops: o.tabStops,
});

// Kleine Überschrift wie „Eyebrow“ auf der Website
const eyebrow = (text) => para(run(text.toUpperCase(), { size: 7.5, color: BRONZE2, spacing: 40 }), { align: AlignmentType.LEFT, before: 160, after: 60 });

// Titel in Versalien mit Bronze-Linie darunter
const title = (text, sub) => [
  para(run(text.toUpperCase(), { size: 21, spacing: 60 }), { align: AlignmentType.LEFT, before: 120, after: sub ? 40 : 220, keepNext: true }),
  ...(sub ? [para(run(sub, { size: 9, color: INK3, italics: true }), { align: AlignmentType.LEFT, after: 220 })] : []),
];
const rule = (color = BRONZE2, after = 220) => new Paragraph({ children: [], spacing: { before: 0, after }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color, space: 1 } } });

// Ausfüllzeilen: Bezeichnung links, Linie rechts
function fillTable(labels, o_h = 520) {
  const L = 2700, R = CONTENT - L;
  return new Table({
    width: { size: CONTENT, type: WidthType.DXA }, columnWidths: [L, R],
    borders: { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none },
    rows: labels.map((t) => new TableRow({ height: { value: o_h, rule: 'atLeast' }, cantSplit: true, children: [
      new TableCell({ width: { size: L, type: WidthType.DXA }, borders: noBorders, verticalAlign: VerticalAlign.BOTTOM,
        children: [para(run(t.toUpperCase(), { size: 8, color: INK3, spacing: 30 }), { align: AlignmentType.LEFT, after: 40 })] }),
      new TableCell({ width: { size: R, type: WidthType.DXA }, verticalAlign: VerticalAlign.BOTTOM,
        borders: { top: none, left: none, right: none, bottom: { style: BorderStyle.SINGLE, size: 4, color: INK3 } },
        children: [para(run(' '), { align: AlignmentType.LEFT, after: 40 })] }),
    ] })),
  });
}

// Unterschriften: zwei Linien nebeneinander
function signatures(leftPrefill, rowH = 900) {
  const G = 700, W = (CONTENT - G) / 2;
  const cell = (pre, cap) => new TableCell({ width: { size: W, type: WidthType.DXA }, verticalAlign: VerticalAlign.BOTTOM,
    borders: { top: none, left: none, right: none, bottom: { style: BorderStyle.SINGLE, size: 4, color: INK } },
    children: [para(run(pre || ' ', { size: 10 }), { align: AlignmentType.LEFT, after: 40 })] });
  const capCell = (cap) => new TableCell({ width: { size: W, type: WidthType.DXA }, borders: noBorders,
    children: [para(run(cap.toUpperCase(), { size: 7.5, color: INK3, spacing: 30 }), { align: AlignmentType.LEFT, before: 60, after: 0 })] });
  const gap = () => new TableCell({ width: { size: G, type: WidthType.DXA }, borders: noBorders, children: [para(run(''))] });
  return new Table({
    width: { size: CONTENT, type: WidthType.DXA }, columnWidths: [W, G, W],
    borders: { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none },
    rows: [
      new TableRow({ height: { value: rowH, rule: 'atLeast' }, cantSplit: true, children: [cell(leftPrefill), gap(), cell('')] }),
      new TableRow({ cantSplit: true, children: [capCell('Ort, Datum'), gap(), capCell('Unterschrift')] }),
    ],
  });
}

const header = new Header({ children: [
  new Paragraph({ children: [new ImageRun({ type: 'png', data: logo, transformation: { width: 190, height: Math.round(190 * 578 / 1800) } })], spacing: { after: 0 } }),
] });
const footer = new Footer({ children: [
  new Paragraph({ border: { top: { style: BorderStyle.SINGLE, size: 4, color: HAIR, space: 6 } }, spacing: { before: 0, after: 0 },
    tabStops: [{ type: TabStopType.RIGHT, position: CONTENT }],
    children: [run('Rechtsanwalt Ali Erkan · Berlin', { size: 7.5, color: INK3, spacing: 20 }), run('\tVerkehrsrecht · Strafrecht', { size: 7.5, color: BRONZE2, spacing: 20 })] }),
] });

const numbering = { config: [
  { reference: 'nums', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
    style: { run: { font: FONT, color: BRONZE, size: PT(10) }, paragraph: { indent: { left: 420, hanging: 420 } } } }] },
  { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT,
    style: { run: { font: FONT, color: BRONZE, size: PT(10) }, paragraph: { indent: { left: 360, hanging: 360 } } } }] },
] };

const embedded = [
  ['Regular', false, false], ['Bold', true, false], ['Italic', false, true],
].map(([n]) => ({ name: FONT, data: fs.readFileSync(path.join(D, `fonts/LibreBaskerville-${n}.ttf`)), characterSet: CharacterSet.ANSI }));

function doc(children, top = 1800) {
  return new Document({
    creator: 'Rechtsanwalt Ali Erkan', title: 'Vollmacht',
    fonts: embedded,
    styles: { default: { document: { run: { font: FONT, size: PT(10), color: INK } } } },
    numbering,
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top, bottom: 1100, left: MARGIN, right: MARGIN, header: 640, footer: 560 } } },
      headers: { default: header }, footers: { default: footer }, children,
    }],
  });
}

const box = '☐';
const boxRun = () => new TextRun({ text: box, font: 'Segoe UI Symbol', size: PT(12), color: BRONZE });

// ---------------- Strafprozessvollmacht ----------------
const straf = doc([
  eyebrow('Mandat · Strafsachen'),
  ...title('Strafprozessvollmacht'),
  rule(),
  para([run('Rechtsanwalt Ali Erkan,', { bold: true })], { align: AlignmentType.LEFT, after: 0 }),
  para(run('Beispielstr. 123'), { align: AlignmentType.LEFT, after: 0 }),
  para(run('11111 Berlin'), { align: AlignmentType.LEFT, after: 200 }),
  para(run('wird hiermit in der'), { align: AlignmentType.LEFT, after: 120 }),
  para([boxRun(), run('  Ermittlungssache'), run('          '), boxRun(), run('  Bußgeldsache'), run('          '), boxRun(), run('  Strafsache')], { align: AlignmentType.LEFT, after: 120 }),
  fillTable(['gegen:', 'Aktenzeichen:']),
  para(run(''), { after: 120 }),
  para(run('Vollmacht zu meiner Verteidigung und Vertretung in allen Instanzen sowie im Vorverfahren erteilt, und zwar auch für den Fall meiner Abwesenheit zur Vertretung nach § 411 II StPO mit ausdrücklicher Ermächtigung auch nach §§ 233 I, 234 StPO, mit der besonderen Befugnis:'), { after: 160 }),
  ...[
    'Strafanträge zu stellen, Rechtsmittel einzulegen, ganz oder teilweise zurückzunehmen oder auf sie zu verzichten und solche auf Strafausspruch und Strafmaß zu beschränken sowie Privat-, Nebenklage zu erheben und zurückzunehmen;',
    'Untervertreter – auch im Sinne des § 139 StPO – zu bestellen;',
    'Anträge auf Entbindung von der Verpflichtung zum Erscheinen in der Hauptverhandlung, Wiedereinsetzung, Haftentlassung, Strafaussetzung, Kostenfestsetzung, Wiederaufnahme des Verfahrens, Anträge nach dem Gesetz über die Entschädigung für Strafverfolgungsmaßnahmen, insbesondere auch für das Betragsverfahren und sonstige Anträge zu stellen;',
    'Gelder, Wertsachen und Urkunden in Empfang zu nehmen, soweit das Verfahren dazu Anlass gibt;',
    'Akteneinsicht zu nehmen.',
  ].map((t) => para(run(t), { numbering: { reference: 'nums', level: 0 }, after: 100 })),
  para(run(''), { after: 300 }),
  signatures('Berlin, '),
]);

// ---------------- Allgemeine Vollmacht ----------------
const rest = doc([
  eyebrow('Mandat · Allgemein'),
  ...title('Vollmacht'),
  rule(BRONZE2, 160),
  para(run('Hiermit wird dem Rechtsanwalt'), { align: AlignmentType.LEFT, after: 40 }),
  para([run('Ali Erkan', { bold: true })], { align: AlignmentType.LEFT, after: 0 }),
  para(run('Beispielstr.'), { align: AlignmentType.LEFT, after: 0 }),
  para(run('10719 Berlin,'), { align: AlignmentType.LEFT, after: 80 }),
  para(run('Vollmacht erteilt'), { align: AlignmentType.LEFT, after: 40 }),
  fillTable(['in Sachen:', 'gegen:', 'wegen:'], 440),
  para(run(''), { after: 60 }),
  para(run('Die Vollmacht gilt als Prozessvollmacht für alle Verfahren und für alle Instanzen unter anderem gemäß §§ 81 ff. ZPO, §§ 302, 374 StPO, § 67 VwGO, § 73 SGG. Bei mehreren Vollmachtgebern haften diese als Gesamtschuldner.'), { after: 120 }),
  para(run('Diese Vollmacht erstreckt sich insbesondere auf die nachfolgend genannten Befugnisse:'), { after: 100 }),
  ...[
    'zur Begründung und Aufhebung von Vertragsverhältnissen und zur Abgabe einseitiger Willenserklärungen, z.B. Kündigungen, Angabe von Kontoverbindungen;',
    'Zustellungen vorzunehmen und entgegenzunehmen;',
    'Rechtsmittel einzulegen, zurückzunehmen oder auf sie zu verzichten;',
    'den Rechtsstreit/das Verfahren oder außergerichtliche Verhandlungen durch Vergleich oder Anerkenntnis zu erledigen;',
    'zur Vertretung und Verteidigung in Straf- und Bußgeldsachen (§§ 302, 374 StPO) einschließlich der Vorverfahren sowie (für den Fall der Abwesenheit) zur Vertretung nach § 411 Abs. 2 StPO, mit ausdrücklicher Ermächtigung auch nach §§ 233 Abs. 1, 234 StPO sowie mit ausdrücklicher Ermächtigung zur Empfangnahme von Ladungen nach § 145a Abs. 2 StPO, zur Stellung von Straf- und anderen nach der Strafprozessordnung zulässigen Anträgen und von Anträgen nach dem Gesetz über die Entschädigung für Strafverfolgungsmaßnahmen, insbesondere auch für das Betragsverfahren;',
    'zur Vertretung in sonstigen Verfahren und bei außergerichtlichen Verhandlungen aller Art, insbesondere in Unfallsachen, zur Geltendmachung von Ansprüchen gegen Schädiger, Fahrzeughalter und deren Versicherer sowie zur Akteneinsicht derartiger Verfahren;',
    'Geld, den Streitgegenstand, Wertsachen und Urkunden sowie die von der Gegenseite, von der Justizkasse oder von Dritten zu zahlenden und/oder zu erstattende Beträge entgegenzunehmen;',
    'die Vollmacht ganz oder teilweise zu übertragen (Untervollmacht);',
    'zur Vertretung vor Verwaltungs- und Sozialgerichten;',
    'zur Durchführung von Neben- und Folgeverfahren, z.B. Arrest und einstweilige Verfügungen, Kostenfestsetzungs-, Zwangsvollstreckungs- und anderer Verfahren, die den Mandatsgegenstand betreffen.',
  ].map((t) => para(run(t, { size: 9.5 }), { numbering: { reference: 'bullets', level: 0 }, after: 30, line: 258 })),
  signatures('', 640),
], 1600);

const out = process.argv[2];
Promise.all([
  Packer.toBuffer(straf).then((b) => fs.writeFileSync(path.join(out, 'Anwaltsvollmacht_STRAFSACHEN_Ali-Erkan.docx'), b)),
  Packer.toBuffer(rest).then((b) => fs.writeFileSync(path.join(out, 'Anwaltsvollmacht_ALLGEMEIN_Ali-Erkan.docx'), b)),
]).then(() => console.log('ok'));
