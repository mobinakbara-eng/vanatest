// Briefbogen im Stil der Website (DIN 5008, Form B): Logo, Libre Baskerville eingebettet, Bronze-Akzente.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle,
  AlignmentType, Header, Footer, TabStopType, VerticalAlign, CharacterSet, PageNumber,
} = require('docx');

const D = __dirname;
const FONT = 'Libre Baskerville';
const INK = '1C1A18', INK2 = '57534D', INK3 = '8F8A83', BRONZE = '6B4A2C', BRONZE2 = '9A7048', HAIR = 'D2CEC8';
const PT = (n) => n * 2;
const MM = (n) => Math.round(n * 56.693);   // mm -> DXA
const logo = fs.readFileSync(path.join(D, 'img/logo.png'));

// DIN 5008: links 25 mm, rechts 20 mm; Anschriftfeld ab 45 mm von oben, 85 mm breit; Infoblock ab 125 mm
const PAGE_W = MM(210), LEFT = MM(25), RIGHT = MM(20), CONTENT = PAGE_W - LEFT - RIGHT;
const ADDR_W = MM(100), INFO_W = CONTENT - ADDR_W;

const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const noBorders = { top: none, bottom: none, left: none, right: none };
const nb = (t) => t.replace(/(§§?|Abs\.|Nr\.) /g, '$1 ');
const run = (text, o = {}) => new TextRun({ text: nb(text), font: FONT, size: PT(o.size || 10.5), color: o.color || INK, bold: o.bold, italics: o.italics, characterSpacing: o.spacing });
const p = (children, o = {}) => new Paragraph({
  children: Array.isArray(children) ? children : [children],
  alignment: o.align || AlignmentType.LEFT,
  spacing: { before: o.before ?? 0, after: o.after ?? 0, line: o.line || 276, lineRule: 'auto' },
  border: o.border, tabStops: o.tabStops,
});
const label = (t) => p(run(t.toUpperCase(), { size: 7, color: INK3, spacing: 30 }), { after: 20 });

// ---------- Kopf / Fuß ----------
const logoRun = (w) => new ImageRun({ type: 'png', data: logo, transformation: { width: w, height: Math.round(w * 578 / 1800) } });
const firstHeader = new Header({ children: [new Paragraph({ children: [logoRun(205)], spacing: { after: 0 } })] });
const otherHeader = new Header({ children: [
  new Paragraph({ children: [logoRun(130)], spacing: { after: 0 } }),
] });
const footerChildren = () => [
  new Paragraph({ border: { top: { style: BorderStyle.SINGLE, size: 4, color: HAIR, space: 6 } }, spacing: { before: 0, after: 0 },
    tabStops: [{ type: TabStopType.RIGHT, position: CONTENT }],
    children: [
      run('Rechtsanwalt Ali Erkan · Meine Adresse · 11111 Berlin · Tel. 030-12345678 · beispiel@mail.de', { size: 7, color: INK3, spacing: 10 }),
      new TextRun({ text: '\tSeite ', font: FONT, size: PT(7), color: BRONZE2 }),
      new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: PT(7), color: BRONZE2 }),
      new TextRun({ text: ' von ', font: FONT, size: PT(7), color: BRONZE2 }),
      new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: PT(7), color: BRONZE2 }),
    ] }),
];

// ---------- Anschriftfeld + Infoblock ----------
const cell = (w, children, o = {}) => new TableCell({ width: { size: w, type: WidthType.DXA }, borders: noBorders, verticalAlign: o.v || VerticalAlign.TOP, children,
  margins: { top: 0, bottom: 0, left: 0, right: o.right || 0 } });

const addressCol = [
  // Rücksendeangabe (Zusatz- und Vermerkzone), mit feiner Linie
  p(run('RA Ali Erkan, Beispielstr. 149, 10623 Berlin', { size: 7, color: INK3, spacing: 5 }),
    { after: 120, border: { bottom: { style: BorderStyle.SINGLE, size: 2, color: HAIR, space: 2 } } }),
  p(run('Behörde')),
  p(run('Abteilung')),
  p(run('Straße')),
  p(run('11111 Berlin')),
];

const infoCol = [
  p(run('RECHTSANWALT', { size: 7.5, color: BRONZE2, spacing: 40 }), { after: 30 }),
  p(run('Ali Erkan', { size: 11, bold: true }), { after: 200 }),
  label('Anschrift'),
  p(run('Meine Adresse', { size: 9.5 })),
  p(run('11111 Berlin', { size: 9.5 }), { after: 160 }),
  label('Kontakt'),
  p([run('Tel:\t', { size: 9.5, color: INK3 }), run('030-12345678', { size: 9.5 })], { tabStops: [{ type: TabStopType.LEFT, position: MM(11) }] }),
  p([run('Fax:\t', { size: 9.5, color: INK3 }), run('030-12345678', { size: 9.5 })], { tabStops: [{ type: TabStopType.LEFT, position: MM(11) }] }),
];

const headTable = new Table({
  width: { size: CONTENT, type: WidthType.DXA }, columnWidths: [ADDR_W, INFO_W],
  borders: { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none },
  rows: [new TableRow({ cantSplit: true, height: { value: MM(45), rule: 'atLeast' }, children: [
    cell(ADDR_W, addressCol, { right: MM(10) }),
    new TableCell({ width: { size: INFO_W, type: WidthType.DXA }, children: infoCol,
      borders: { top: none, bottom: none, right: none, left: { style: BorderStyle.SINGLE, size: 6, color: BRONZE2, space: 0 } },
      margins: { left: MM(5), right: 0, top: 0, bottom: 0 } }),
  ] })],
});

const embedded = ['Regular', 'Bold', 'Italic'].map((n) => ({ name: FONT, data: fs.readFileSync(path.join(D, `fonts/LibreBaskerville-${n}.ttf`)), characterSet: CharacterSet.ANSI }));

const doc = new Document({
  creator: 'Rechtsanwalt Ali Erkan', title: 'Briefbogen',
  fonts: embedded,
  styles: { default: { document: { run: { font: FONT, size: PT(10.5), color: INK }, paragraph: { spacing: { after: 160 } } } } },
  sections: [{
    properties: {
      titlePage: true,
      page: { size: { width: PAGE_W, height: MM(297) }, margin: { top: MM(45), bottom: MM(25), left: LEFT, right: RIGHT, header: MM(12), footer: MM(10) } },
    },
    headers: { first: firstHeader, default: otherHeader },
    footers: { first: new Footer({ children: footerChildren() }), default: new Footer({ children: footerChildren() }) },
    children: [
      headTable,
      p(run(''), { after: 360 }),
      // Versandvermerk wie im Original
      p([run('Nur per E-Mail/[per beA]: ', { bold: true }), run('beispiel@mail.de', { bold: true, color: BRONZE })], { after: 360 }),
      // Schreibbereich
      p(run(''), { after: 160 }),
    ],
  }],
});

Packer.toBuffer(doc).then((b) => { fs.writeFileSync(path.join(process.argv[2], 'Briefkopf_Ali-Erkan.docx'), b); console.log('ok'); });
