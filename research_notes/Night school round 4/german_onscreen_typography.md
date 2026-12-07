# German On-Screen Typography for Short Vertical Videos (captions, kinetic type, number graphics)

Scope note: the primary sources are subtitle style guides (Netflix German TTSG, the joint ARD/ORF/SRF/ZDF Untertitel-Standards as published by ZDF) plus orthography sources (Rat für deutsche Rechtschreibung, the Duden and DIN 5008, these last two mostly through secondary sources). None of these sources covers social-media kinetic captions directly. Where these notes adapt broadcast rules to 9:16 reels, the point is listed under "Inferences".

Fetch caveats: the first Netflix URL tried (article 216014517) served the *Swedish* guide. The German guide is article 217351587 (cited below). The PDF texts of DIN 5008 and of the TU Dortmund subtitle guide could not be extracted, and bbc.co.uk and the unige.ch Swiss guide blocked fetching.

## 1. Breaking long German compounds (Tilgungszuschuss, Effizienzhaus, Mietpreisbremse)

### Takeaway
Professional German subtitle guides say do not hyphenate a word across a line break. Break between words, at semantic or grammatical units, and keep the subtitle bottom-heavy. No broadcast or streaming guide endorses soft hyphens or breaks inside a compound. For words too long for a line, the choices are rewording, giving the word its own line or card, or (in accessibility and Leichte Sprache practice) a visible hyphen or Mediopunkt at the morpheme boundary. The research on whether that helps readers is mixed.

### Cited Findings
- Netflix German TTSG: "Do not split words with a hyphen over two lines via a line break, unless the word is hyphenated." Keep grammatical and semantic units together. — [Netflix German Timed Text Style Guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- Netflix DE: avoid leaving only one or two short words on the top line. Where several breaks are possible, prefer a bottom-heavy pyramid. No more than three sentences per subtitle. — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- ARD/ORF/SRF/ZDF standards: spelling follows current official orthography ("Es gelten die Regeln der neuen deutschen Rechtschreibung"). No separate rule on Worttrennung in the published page. In children's programming, compounds familiar from everyday life are written closed and unfamiliar ones are hyphenated: "Gekoppelt wird alles, was außerhalb der Alltagserfahrung der Kinder liegt". Scrolling is not used. — [ZDF Untertitel-Standards](https://www.zdf.de/unternehmen/verantwortung/barrierefreiheit-untertitel-standards-100.html)
- Leichte Sprache: the Netzwerk Leichte Sprache and BITV 2.0 rule sets split long compounds with a hyphen (e.g. "Bundes-Tag"). Christiane Maaß (Uni Hildesheim, 2014) proposed the Mediopunkt (·) instead, because it keeps the word orthographically correct and the second part need not be capitalised. — [Uni Hildesheim, Mediopunkt](https://www.uni-hildesheim.de/media/fb3/uebersetzungswissenschaft/Leichte_Sprache_Seite/Publikationen/Antworten_zu_Leichter_Sprache__Forschungsstand/8._Mediopunkt.pdf); [Netzwerk Leichte Sprache, Worttrennung](https://www.netzwerk-leichte-sprache.de/fileadmin/content/documents/regeln/Information-zur-Worttrennung_Leichte-Sprache.pdf)
- Mixed evidence, reported in a secondary summary of search results: a Bremen test found the hyphen tended to cause misreadings, while a Cologne study (LeiSA) found it aids reading of longer words, with a caution against splitting too many words. The Duden language advisory reportedly does not recommend generalised compound hyphenation. — [LeiSA Uni Köln](https://leisa-leichtesprache.uni-koeln.de/pdfs/LeiSAparti-PDF-5-barrierefrei.pdf); [Duden: Leichte Sprache](https://www.duden.de/sprachwissen/sprachratgeber/Leichte-Sprache) (only partly readable; treat as secondary)
- Zurich canton guidelines prefer avoidance: "Wenn möglich verwenden wir kurze und vermeiden lange Wörter. Zusammengesetzte Wörter lösen wir wenn möglich auf." — [Kanton Zürich, Regeln für Leichte Sprache](https://www.zh.ch/de/webangebote-entwickeln-und-gestalten/inhalt/barrierefreiheit/regeln-fuer-leichte-sprache.html)
- Research (SURE project): subtitles segmented along natural linguistic units perform better. — [CORDIS, The science behind subtitling](https://cordis.europa.eu/article/id/242820-the-science-behind-subtitling-how-to-enhance-the-user-experience/de?format=pdf)

### Inferences
- Default rule for reels: never insert a hyphen (soft or hard) inside a compound in a caption. A word-by-word or 1–3-word kinetic caption sidesteps the problem. Show "Tilgungszuschuss" (16 chars), "Effizienzhaus" (13) or "Mietpreisbremse" (15) as a single unit on its own line, and if needed scale the font down for that word alone rather than breaking it.
- Fallback for very long keywords (20+ chars, e.g. "Gebäudeenergiegesetz", 20): (a) give the word its own line or card at a reduced size; (b) for headline or explainer graphics only, stack at the morpheme boundary with a visible hyphen ("Gebäude-/energiegesetz"), breaking only at the Fugen-s or between stems (Tilgungs|zuschuss, Effizienz|haus, Mietpreis|bremse). Never break mid-stem (e.g. "Tilgungszu-schuss").
- An alternative for kinetic emphasis is to animate the two morphemes in sequence on the same line, e.g. "MIETPREIS" then "BREMSE" appended, with no hyphen. This is a creative device, not a sourced rule.
- Soft hyphens (U+00AD) cause trouble in animation tools: the break point moves when text scales or reflows. Set manual line breaks instead. (Inference, not sourced.)

### Gaps
- No source found on compound handling specifically in social or kinetic captions.
- The DIN 1450 / DIN 5008 text could not be retrieved, so any statements on line breaks there are unverified.
- The full ARD standards PDF was not read directly. The ZDF page reproduces the joint standards.

## 2. Reading speed and line length for German captions

### Takeaway
German broadcast captions are calibrated at 13–15 characters per second with at most 37 characters per line (ARD/ZDF), Netflix DE at 17 cps (20 cps SDH) with at most 42 characters per line, two lines maximum. German words are longer on average, so a cps limit is the more reliable measure than words per minute.

### Cited Findings
- ARD/ORF/SRF/ZDF: at most 37 characters per line, at most two lines, centred block at the bottom of the frame. Display time follows the character count, with a minimum of 1 second. Base reading speed 13–15 characters per second. Children up to 13: at most 11 cps. Preschool: down to 9 cps. Minimum gap of 1 frame between subtitles. Double-height text "wegen der besseren Lesbarkeit". — [ZDF Untertitel-Standards](https://www.zdf.de/unternehmen/verantwortung/barrierefreiheit-untertitel-standards-100.html)
- Netflix DE: 42 characters per line, 2 lines. Adults 17 cps, children 13 cps. SDH: adults 20 cps, children 17 cps. — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- Netflix general: each event lasts at least 5/6 s (20 frames) and at most 7 s. Only glyphs on the Netflix Glyph List may be used. — [Netflix Timed Text Style Guide: General Requirements](https://backlothelp.netflix.com/hc/en-us/articles/215758617)
- BBC (secondary reproduction): 160–180 wpm, or 0.33–0.375 s per word. Good line breaks help, but well-edited text and good timing take precedence over an ideal break. — [Clevercast summary of BBC Subtitling Guidelines](https://clevercast.com/bbc-subtitling-guidelines)
- Eye-tracking study (English, Polish and Spanish viewers, not German): at 12, 16 and 20 cps most viewers could keep up with the subtitles and still follow the image. — [Szarkowska & Gerber-Morón 2018, PLOS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC6007935/)

### Inferences
- For reels with word-by-word or short-phrase kinetic captions, the cps budget is set by the speaker, not the editor. Check that each caption chunk is on screen for at least about 0.3 s per word and for ~1/15 s per character (ARD 15 cps). A 16-char compound therefore needs about 1.1 s to be read comfortably. If the speaker rushes it, hold the word longer, start it early, or use a keyword card.
- Vertical 9:16 frames at caption size usually fit far fewer than 37 characters per line. A practical cap of about 15–22 characters per line, 1–2 lines, keeps the pyramid logic. (Inference from the broadcast caps scaled to the narrow frame.)
- Apply the 160–180 wpm BBC figure to German with caution: longer German words mean fewer wpm at the same cps.

### Gaps
- I found no German-specific eye-tracking study on caption speed or compound length.
- I found no source giving a German wpm norm for subtitles.

## 3. Number, currency, date and percent formats (DIN 5008, Duden, Netflix DE)

### Takeaway
German conventions: a decimal comma; a period (or a thin space) as the thousands separator; the currency symbol after the amount with a space ("300 €"); a space before % ("40 %"); "Uhr" times with a colon ("8:30 Uhr"). For ranges the Duden prefers an en dash without spaces ("3–4 €", so "4–4,5 %"), while DIN 5008 puts spaces around it ("3 – 4 €"). Use non-breaking (ideally narrow) spaces so the number and its unit never separate.

### Cited Findings
- Netflix DE numbers: write out 1–12, use digits above 12. Rules may be broken for space or reading speed. Thousands separator is a period for numbers of 5+ digits ("50.300", "120.000"). Currency symbol follows the number ("300 $"). Use symbols only with digits, so "3 Millionen Dollar", "4 Mrd. Dollar". Percent takes a space ("14 %"). Units are abbreviated with a space ("6 km", "5 °C"). Time with a colon ("8:30 Uhr", "19:30 Uhr"); whole hours without minutes ("7 Uhr"). Durations "1,5 Std.", "30 Min." — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- ARD/ZDF: spell out 1 to 12 where possible, with exceptions mainly for time and measurement values. In children's programming always use digits. — [ZDF Untertitel-Standards](https://www.zdf.de/unternehmen/verantwortung/barrierefreiheit-untertitel-standards-100.html)
- Percent: a protected space goes between number and % (as with units). The Duden recommends a smaller fixed space, and DIN 5008 also prescribes a space. — [Wikipedia/Wikiwand: Prozentzeichen](https://wikiwand.com/de/articles/%25) (secondary)
- Currency (DIN 5008, secondary): put a space between amount and currency, and in running text the currency comes after the amount. Example "1 234,56 EUR". EUR, Euro and € are all acceptable. — [Haufe Akademie blog on DIN 5008](https://www.haufe-akademie.de/blog/?p=46901). Conflicting: a Uni Regensburg leaflet on the 2020 revision says amounts are grouped with a point every three digits ("1.000.000,00 Euro"). — [Uni Regensburg DIN 5008 leaflet](https://www.uni-r.de/assets/zentrum-sprache-kommunikation/dokumente/schreibberatung/Leporello-DIN5008_Linksbund.pdf). The primary DIN text was not verified.
- Protected spaces: U+00A0 (no-break space) and U+202F (narrow no-break space). — [LibreOffice: Typografie und Textverarbeitung](https://www.libreoffice.org/assets/Uploads/Typografie-und-Textverarbeitung-V62.odt)
- Bis-Strich (en dash, U+2013): the Duden sets it without spaces ("3–4 €", "1961–1989", "§§ 70–73"), but full dates take spaces ("13. August 1961 – 9. November 1989"). DIN 5008 sets spaces ("3 € – 4 €" or "3 – 4 €"). Many typographers use a thin space. Don't use the dash with "von … bis": write "von Mo. bis Do.". Streckenstrich: Duden "Wien–Krakau", DIN "Wien – Krakau". — [Wikipedia: Halbgeviertstrich](https://de.wikipedia.org/wiki/Halbgeviertstrich)
- DIN 5008 (secondary): "bis" can be replaced by a dash for space reasons, with a space before and after, but write "bis" out where possible. — [Uni Passau DIN 5008 sheet](https://www.uni-passau.de/fileadmin/dokumente/beschaeftigte/kommunikation_marketing/webredaktion/DIN_5008.pdf) (via search snippet)

### Inferences
- Recommended house formats for VANA and ImmoCare graphics:
  - Money: "30.000 €" (period as thousands separator, non-breaking space, € after). Large rounded figures: "1,2 Mio. €" or "1,2 Millionen Euro". Avoid "€30k" (Anglicism) unless it is a deliberate style. Spoken "dreißigtausend" → on-screen "30.000 €".
  - Percent: "40 %" with a narrow no-break space (U+202F). In big kinetic number animations, where % is a separately animated element, keep a visible small gap rather than gluing it on.
  - Ranges: "4–4,5 %" (Duden, en dash, no spaces) is the cleaner typographic choice. "bis zu 70 %" is better in captions because it matches the speech.
  - Area: "120 m²", using the superscript-two glyph (U+00B2), not "m2" or "qm" (qm is common in property listings but informal).
  - Dates: "1. Januar 2026" or "01.01.2026". In captions prefer a written-out month (matches speech, avoids an ambiguous digit string). Time: "18 Uhr", "8:30 Uhr".
  - Decimal comma always ("1,5 %", never "1.5 %").
- Common German advertising practice often drops the space ("40%", "30.000€"). This is widespread but technically non-standard. Pick one convention and apply it consistently. (Observation, not sourced.)
- When animating a number counter (e.g. counting up to 30.000 €), insert the thousands period at the right positions as the digits change, and use tabular figures so the width doesn't jitter. (Inference.)

### Gaps
- I could not read DIN 5008 itself (PDFs failed to extract). The thousands-separator conflict (space vs point) remains open in secondary sources. Netflix DE and general German usage favour the period.
- No sourced data on what share of German ads drop the space before % or €.

## 4. All caps, ß → ẞ, umlauts in display fonts

### Takeaway
Since 2017 the official rules allow the capital ẞ (U+1E9E) as an option alongside "SS" (STRASSE / STRAẞE). Netflix DE prohibits ẞ and requires "SS" because of device glyph support. For burned-in video text, device support doesn't matter, but the chosen font must actually contain the ẞ glyph, and many fonts don't.

### Cited Findings
- Rat für deutsche Rechtschreibung, 29 June 2017 update (§ 25 E3): capital ẞ is permitted as an option, and "SS" remains valid. Example: Straße – STRASSE – STRAẞE. The stated motivation is proper names in identity documents (GROSSMANN: Großmann or Grossmann?). — [Rat für deutsche Rechtschreibung, PM 29.06.2017](https://www.rechtschreibrat.com/DOX/rfdr_PM_2017-06-29_Aktualisierung_Regelwerk.pdf); [Unicode mailing list](https://corp.unicode.org/pipermail/unicode/2017-June/005600.html)
- Capital ẞ was encoded in ISO/Unicode in 2008. — [Wikipedia: ß](https://en.wikipedia.org/wiki/%C3%9F)
- Netflix DE: when capitalised, ß becomes "SS". Do not use U+1E9E, because many devices don't support it. — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- Font coverage: many fonts still lack ẞ (e.g. the Ubuntu font family; many Windows system fonts). — [Ubuntu Font Coverage: German](https://wiki.ubuntu.com/UbuntuFont/Coverage/German); [Microsoft Tech Community](https://techcommunity.microsoft.com/discussions/to-do/adding-the-character-%C3%9F-unicode-u1e9e-to-all-windows-fonts/4002031). Glyph design notes for ẞ: [LucasFonts: The shape of 1E9E](https://lucasfonts.com/learn/1E9E)
- Poppins: I could not confirm from a source whether it includes U+1E9E (search returned only truncated glyph listings). — [Fontsource Poppins](https://fontsource.org/fonts/poppins/about)
- Netflix DE capitalisation details: forced narratives in ALL CAPS (long passages in sentence case). Write "Ok/ok", never "OK"/"Okay". — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- All-caps text is generally harder to read because word shapes lose ascenders and descenders, so use caps sparingly for short emphasis and titles. Semibold weights may lack contrast on screen, and high-contrast display cuts suit large type, not running text. — [dpunkt Leseprobe, Kapitel 5 "Eine gute Schrift"](https://www.assets.dpunkt.de/leseproben/13667/Kapitel%205_%20Eine%20gute%20Schirft.pdf) (via search summary)

### Inferences
- Rule: in ALL-CAPS kinetic text, words with ß (e.g. "GROSS", "STRASSE", "HEIZUNGSGESETZ" has none, "ZUSCHUSS" uses ss anyway) take "SS" by default. This is safe in any font and matches Netflix. Use "ẞ" only if the font has a designed glyph (test by typing ẞ, U+1E9E). A fallback-font ẞ looks visibly wrong in a heavy display face. Never let a tool's uppercase transform leave a lowercase "ß" inside caps text: many text engines map ß→SS, but some leave ß or render ẞ.
- Umlauts on capitals (Ä Ö Ü) extend above cap height. In tight all-caps stacks with reduced leading, the dots can collide with the line above or get cropped by text boxes or masks. Keep leading at about 1.0–1.1 at minimum for caps and test strings like "ÜBER", "FÖRDERUNG", "ÄNDERUNG" for clipping. In very heavy weights (Black/ExtraBold) at small sizes, the umlaut dots can merge with the letter. Check legibility at phone size. (Inference; no direct source found.)
- Fonts to verify for German glyph support: the Latin Extended-A set plus U+1E9E, „ " German quotes, –, …, U+202F. (The immocare-reel skill description in this environment names Poppins as the ImmoCare caption font. Check Poppins for ẞ before using it.)
- Mixed case is more legible for German captions than all caps, and German noun capitalisation carries meaning. Keep running captions in sentence case and reserve all caps for single highlighted keywords.

### Gaps
- No primary source on umlaut-dot legibility in heavy display fonts.
- Poppins ẞ coverage is unconfirmed.

## 5. Emphasis, italics, quotation marks and line balance, adapted to social captions

### Takeaway
Netflix DE limits italics to foreign words, voices from electronic media, voice-over and lyrics, and allows italic emphasis only for words clearly stressed when punctuation can't convey it. Broadcast captions (ARD/ZDF) rely on colour for speakers and asterisks for sound and music. Line balance: a bottom-heavy pyramid, no orphaned one or two words on the top line, semantic units kept together.

### Cited Findings
- Netflix DE emphasis: italicise only clearly stressed words that punctuation can't render, e.g. "Der Ball gehört *mir*!" Italics for foreign words not in regular German usage (Duden or high usage frequency), media voices, voice-over. No italics for company names or text read aloud. — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- Netflix DE quotation marks: double quotes with no internal spaces, single quotes for nested quotes. Titles of works go in quotes. Ellipsis as the single character U+2026. Dual speakers marked with a hyphen with no space. — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587)
- ARD/ZDF: colours white, yellow, cyan and green on black for different speakers. Red and blue avoided for poor legibility, magenta avoided where possible. Sound and music captions framed by asterisks. Speaker changes in the same colour marked with a dash. — [ZDF Untertitel-Standards](https://www.zdf.de/unternehmen/verantwortung/barrierefreiheit-untertitel-standards-100.html)
- Line shape: Netflix DE prefers a bottom-heavy pyramid and avoids one or two short words on the top line. — [Netflix German TTSG](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217351587). BBC (secondary): good breaks help, but timing and editing take precedence. — [Clevercast BBC summary](https://clevercast.com/bbc-subtitling-guidelines)

### Inferences
- For reels, colour and weight replace italics as the emphasis device (e.g. the ImmoCare orange accent, VANA marker highlights). Highlight at most 1 keyword per caption chunk, and prefer the meaning-bearing noun (often the compound itself: "Mietpreisbremse").
- German quotation marks in on-screen text: use German „…" (U+201E/U+201C) rather than English "…", for a native look. Netflix uses straight double quotes for device reasons, which don't apply to burned-in graphics. (Inference; the Duden standard is „…", which was not directly sourced here.)
- Break German captions before the verb cluster or after a complete phrase. Never separate article and noun ("die / Mietpreisbremse"), number and unit ("30.000 / €"), preposition and object, or a negation from its word. A two-line chunk should be bottom-heavy.
- Avoid red and blue on busy backgrounds for caption text (ARD/ZDF). Use a solid or shadowed backing for legibility.

### Gaps
- No German-language source found specifically on social or kinetic caption emphasis practice.
- The Duden's own quotation-mark rule text was not fetched.
