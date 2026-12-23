#!/usr/bin/env python3
"""Make the English page (/en/) from the German index.html.

Every pair is an exact piece of the German HTML and its English text. A pair that no longer
matches stops the build, so a change to the German page can't silently leave German text in /en/.
usage as a script: python3 tools/i18n_en.py <de index.html> <en index.html>
"""
import sys

PAIRS = [
    # client voices
    ('data-label="Kundenstimmen"', 'data-label="Clients"'),
    ('Was Kunden <span class="out">sagen.</span>', 'What clients <span class="out">say.</span>'),
    ('„Die Website ist ruhig, seriös und schnell, und meine Mandanten können sie auf Deutsch, Englisch und Türkisch lesen. Ich bin mit dem Ergebnis sehr zufrieden.“', '“The website is calm, serious and fast, and my clients can read it in German, English and Turkish. I am very happy with the result.”'),
    ('„Auf unserer Website sehen Kunden sofort, was wir machen und wie der Ablauf ist. Ich bin mit dem Ergebnis sehr zufrieden.“', '“On our website customers see at once what we do and how it works. I am very happy with the result.”'),
    ('<b>Rechtsanwalt Ali Erkan</b>, Berlin <a class="ref" href="/referenz-kanzlei-erkan/">Zur Referenz <span>→</span></a>', '<b>Ali Erkan</b>, lawyer, Berlin <a class="ref" href="/referenz-kanzlei-erkan/" hreflang="de">Case study (German) <span>→</span></a>'),
    ('<a class="ref" href="/referenz-vana-management/">Zur Referenz <span>→</span></a>', '<a class="ref" href="/referenz-vana-management/" hreflang="de">Case study (German) <span>→</span></a>'),
    ('<p class="qnote">Den Wortlaut haben wir vorgeschlagen, beide Kunden haben ihren Text gelesen und im Dezember 2026 freigegeben. Eine Gegenleistung gab es nicht.</p>', '<p class="qnote">Translated from German. We suggested the wording; both clients read their text and approved it in December 2026. Nothing was given in return.</p>'),
    # head
    ('<html lang="de"', '<html lang="en"'),
    ('<title>Webagentur Berlin für Websites &amp; KI-Automatisierung | DOP</title>', '<title>DOP · Berlin web agency for websites &amp; AI automation</title>'),
    ('<meta property="og:locale" content="de_DE">', '<meta property="og:locale" content="en_GB">'),
    ('<meta property="og:title" content="DOP · Webagentur Berlin für Websites &amp; KI-Automatisierung">', '<meta property="og:title" content="DOP · Berlin web agency for websites &amp; AI automation">'),
    ('<meta property="og:description" content="Schnelle Websites, n8n-Automatisierung und KI-Agenten aus Berlin. Weniger Handarbeit, mehr Anfragen.">', '<meta property="og:description" content="Fast websites, n8n automation and AI agents from Berlin. Less manual work, more enquiries.">'),
    ('<meta property="og:url" content="https://dop-agency.com/">', '<meta property="og:url" content="https://dop-agency.com/en/">'),
    ('<nav class="foot-links" aria-label="Leistungen">', '<nav class="foot-links" aria-label="Services (German)" lang="de">'),
    ('content="DOP ist eine Webagentur in Berlin für schnelle Websites, n8n-Automatisierung und KI-Agenten. Weniger Handarbeit, mehr Anfragen. Kostenloses Erstgespräch."',
     'content="DOP is a Berlin web agency for fast websites, n8n automation and AI agents. Less manual work, more enquiries. Free first call."'),
    ('Helle Agentur-Website für ein Berliner Studio für Webentwicklung und KI-Automatisierung. Schwarze Partikel-Skulpturen lösen sich beim Scrollen in Staub auf und formen das nächste Motiv; mit Ersparnis-Rechner, Projekt-Laufband und Kontaktformular.',
     'Light agency website for a Berlin studio for web development and AI automation. Black particle sculptures turn to dust on scroll and form the next motif; with a savings calculator, a project belt and a contact form.'),
    ('<link rel="canonical" href="https://dop-agency.com/">', '<link rel="canonical" href="https://dop-agency.com/en/">'),
    # nav
    ('aria-label="DOP Startseite"', 'aria-label="DOP home"'),
    ('aria-label="Hauptnavigation"><a href="#websites">Websites</a><a href="#automation">Automatisierung</a><a href="#ki">KI-Agenten</a><a href="#projekte">Projekte</a><a href="#rechner">Rechner</a>',
     'aria-label="Main navigation"><a href="#websites">Websites</a><a href="#automation">Automation</a><a href="#ki">AI agents</a><a href="#projekte">Projects</a><a href="#rechner">Calculator</a>'),
    ('<a class="lang" href="/en/" hreflang="en" lang="en" aria-label="English version">EN</a><a class="talk" href="#kontakt">Kontakt</a>',
     '<a class="lang" href="/" hreflang="de" lang="de" aria-label="Deutsche Version">DE</a><a class="talk" href="#kontakt">Let’s talk</a>'),
    ('aria-label="Menü öffnen"', 'aria-label="Open menu"'),
    ('aria-label="Mobile Navigation"', 'aria-label="Mobile navigation"'),
    ('<small>02</small>Automatisierung</a><a href="#ki"><small>03</small>KI-Agenten</a><a href="#projekte"><small>04</small>Projekte</a><a href="#rechner"><small>05</small>Rechner</a>',
     '<small>02</small>Automation</a><a href="#ki"><small>03</small>AI agents</a><a href="#projekte"><small>04</small>Projects</a><a href="#rechner"><small>05</small>Calculator</a>'),
    ('<small>06</small>Kontakt</a>', '<small>06</small>Contact</a>'),
    # bridges
    ('Wir verbinden <b>Design</b> und <b>Technologie</b>, damit Ihr Betrieb wächst.', 'We connect <b>design</b> and <b>technology</b> so your business grows.'),
    ('Und dann arbeitet Ihre Website weiter. <b>Auch nachts.</b>', 'And then your website keeps working. <b>Even at night.</b>'),
    ('Jede Anfrage bekommt eine <b>Antwort</b>.', 'Every enquiry gets an <b>answer</b>.'),
    ('Alles aus <b>einer Hand</b>. Aus Berlin.', 'Everything from <b>one team</b>. From Berlin.'),
    # hero
    ('Berliner Studio für Web &amp; KI', 'Berlin studio for web &amp; AI'),
    ('<h1 class="split">Weniger Klicks. <span class="out">Mehr Kunden.</span></h1>', '<h1 class="split">Fewer clicks. <span class="out">More clients.</span></h1>'),
    ('Wir bauen <b>Websites, die verkaufen</b>, und <b>Prozesse, die sich selbst erledigen</b>. An der Schnittstelle von Design, Technologie und KI.',
     'We build <b>websites that sell</b> and <b>processes that run themselves</b>. Where design, technology and AI meet.'),
    ('Erstgespräch buchen <span>→</span>', 'Book a first call <span>→</span>'),
    ('>Ersparnis berechnen<', '>Calculate savings<'),
    # 01
    ('<h2 class="split">Websites, die <span class="out">verkaufen.</span></h2>', '<h2 class="split">Websites that <span class="out">sell.</span></h2>'),
    ('Design und Entwicklung aus einer Hand: schnell, mobil, auffindbar. Jede Seite hat ein Ziel, nämlich Anfragen, die direkt im CRM landen.',
     'Design and development from one team: fast, mobile, easy to find. Every page has one goal: enquiries that land straight in your CRM.'),
    ('<li>Unternehmensseiten</li><li>Landingpages</li><li>Web-Apps &amp; Portale</li>', '<li>Company websites</li><li>Landing pages</li><li>Web apps &amp; portals</li>'),
    # 02
    ('data-label="Automatisierung"', 'data-label="Automation"'),
    ('02 — Automatisierung', '02 — Automation'),
    ('<h2 class="split">Null <span class="out">Handgriffe.</span></h2>', '<h2 class="split">Zero <span class="out">manual steps.</span></h2>'),
    ('Aus eigener Praxis: In unserem Ferienwohnungs-Betrieb ImmoCare4U haben wir Smoobu mit Booking.com, Airbnb, WhatsApp und E-Mail zu einem Ablauf verbunden.',
     'From our own business: at ImmoCare4U, our short-term rental company, we connected Smoobu with Booking.com, Airbnb, WhatsApp and email into one flow.'),
    ('<li>Buchung über Booking.com oder Airbnb</li><li>Smoobu bündelt alle Buchungen</li><li>Gast bekommt Infos per WhatsApp</li><li>Bestätigung per E-Mail</li>',
     '<li>Booking via Booking.com or Airbnb</li><li>Smoobu collects every booking</li><li>Guest gets the details on WhatsApp</li><li>Confirmation by email</li>'),
    ('Praxisbeispiel ImmoCare4U ansehen <span>→</span>', 'See the ImmoCare4U case (in German) <span>→</span>'),
    # 03
    ('data-label="KI-Agenten"', 'data-label="AI agents"'),
    ('03 — KI-Agenten', '03 — AI agents'),
    ('<h2 class="split">Antwort in <span class="out">Sekunden.</span></h2>', '<h2 class="split">Answers in <span class="out">seconds.</span></h2>'),
    ('KI-Agenten beantworten Anfragen per Mail, Instagram und WhatsApp, auf Deutsch, rund um die Uhr.',
     'AI agents answer enquiries by email, Instagram and WhatsApp, in German and English, around the clock.'),
    ('Ist die Wohnung vom 12.–15. frei?', 'Is the flat free from the 12th to the 15th?'),
    ('Ja! Ich habe sie für Sie reserviert. Der Check-in-Link kommt per WhatsApp. ✓', 'Yes! I’ve reserved it for you. The check-in link is on its way via WhatsApp. ✓'),
    ('Beispiel · Antwort nach 42 Sekunden', 'Example · answered after 42 seconds'),
    # expertise
    ('<h3>Strategie</h3><p>Potenzialanalyse</p><p>Prozessanalyse</p><p>ROI-Berechnung</p>', '<h3>Strategy</h3><p>Potential analysis</p><p>Process analysis</p><p>ROI calculation</p>'),
    ('<p>Branding-Assets</p>', '<p>Branding assets</p>'),
    ('<h3>Technik</h3><p>Webentwicklung</p><p>Web-Apps</p><p>Schnittstellen &amp; API</p>', '<h3>Technology</h3><p>Web development</p><p>Web apps</p><p>Integrations &amp; APIs</p>'),
    ('<p>n8n-Workflows</p><p>KI-Agenten</p><p>CRM &amp; Dokumente</p>', '<p>n8n workflows</p><p>AI agents</p><p>CRM &amp; documents</p>'),
    # projects
    ('data-label="Projekte"', 'data-label="Projects"'),
    ('04 — Projekte', '04 — Projects'),
    ('<h2 class="split">Ausgewählte <span class="out">Projekte.</span></h2>', '<h2 class="split">Selected <span class="out">projects.</span></h2>'),
    ('Website öffnen (neuer Tab)', 'open website (new tab)'),
    ('alt="Website ImmoCare4U"', 'alt="ImmoCare4U website"'),
    ('Immobilienmanagement · Smoobu-Automation + Web', 'Property management · Smoobu automation + web'),
    ('alt="AORA Betriebs-Workspace"', 'alt="AORA operations workspace"'),
    ('Betriebs-Workspace · Web-App', 'Operations workspace · Web app'),
    ('alt="Maxim Matcha-Dosen Verpackungsdesign"', 'alt="Maxim matcha tins packaging design"'),
    ('Matcha-Dosen · Packaging & Branding', 'Matcha tins · Packaging & branding'),
    ('alt="Website VANA Management"', 'alt="VANA Management website"'),
    ('Sanierung · Website', 'Renovation · Website'),
    ('alt="Website Ali Erkan Rechtsanwalt"', 'alt="Ali Erkan law firm website"'),
    ('Rechtsanwalt · Website', 'Lawyer · Website'),
    ('Personal Branding · Social Media', 'Personal branding · Social media'),
    ('alt="Goodtime Coffee Becher und Branding"', 'alt="Goodtime Coffee cups and branding"'),
    ('Branding · Menü & Becher', 'Branding · Menu & cups'),
    ('<p>Ihr Projekt<br><span class="out">als Nächstes?</span></p><a class="btn" href="#kontakt">Anfragen <span>→</span></a>',
     '<p>Your project<br><span class="out">next?</span></p><a class="btn" href="#kontakt">Get in touch <span>→</span></a>'),
    ('aria-label="Vorheriges Projekt"', 'aria-label="Previous project"'),
    ('aria-label="Nächstes Projekt"', 'aria-label="Next project"'),
    ('alt="Ali Erkan Rechtsanwalt"', 'alt="Ali Erkan law firm"'),
    # calculator
    ('data-label="Rechner"', 'data-label="Calculator"'),
    ('<span class="idx">05 — Rechner</span><h2>Was kostet Sie <span class="out">Handarbeit?</span></h2><p>Schieben Sie die Regler. Die Säulen zeigen, was sich über fünf Jahre ansammelt. Wir rechnen mit 48 Arbeitswochen im Jahr.</p>',
     '<span class="idx">05 — Calculator</span><h2>What does manual work <span class="out">cost you?</span></h2><p>Move the sliders. The columns show what adds up over five years. We count 48 working weeks a year.</p>'),
    ('Stunden pro Woche für Routinearbeit <b id="hOut">9 Std.</b>', 'Hours per week of routine work <b id="hOut">9 hrs</b>'),
    ('Kosten pro Stunde <b id="rOut">', 'Cost per hour <b id="rOut">'),
    ('<small>Pro Jahr</small><b id="yOut">12.960 €</b><em id="tOut">432 Stunden, die Ihr Team zurückbekommt</em><em id="fOut">In 5 Jahren: 64.800 €</em>',
     '<small>Per year</small><b id="yOut">12,960 €</b><em id="tOut">432 hours your team gets back</em><em id="fOut">In 5 years: 64,800 €</em>'),
    ('Im Erstgespräch besprechen <span>→</span>', 'Discuss it in a first call <span>→</span>'),
    # process
    ('data-label="Ablauf"', 'data-label="Process"'),
    ('<span class="idx">06 — Ablauf</span><h2>So arbeiten <span class="out">wir.</span></h2>', '<span class="idx">06 — Process</span><h2>How we <span class="out">work.</span></h2>'),
    ('<h3>Erstgespräch</h3><p>Wir schauen uns Ihre Abläufe an und finden, was am meisten Zeit kostet.</p><em>Woche 1</em>',
     '<h3>First call</h3><p>We look at how you work today and find what costs the most time.</p><em>Week 1</em>'),
    ('<h3>Konzept &amp; Angebot</h3><p>Ein klarer Plan: was gebaut wird, wie es aussieht und wann es fertig ist.</p><em>Woche 1–2</em>',
     '<h3>Concept &amp; quote</h3><p>A clear plan: what gets built, how it looks and when it is ready.</p><em>Week 1–2</em>'),
    ('<h3>Umsetzung</h3><p>In kurzen Etappen, mit Feedback zu jedem Zwischenstand.</p><em>Ab Woche 2</em>',
     '<h3>Build</h3><p>In short stages, with your feedback on every step.</p><em>From week 2</em>'),
    ('<h3>Launch &amp; Betreuung</h3><p>Live-Gang, Einweisung Ihres Teams und Weiterentwicklung.</p><em>Laufend</em>',
     '<h3>Launch &amp; support</h3><p>Go-live, training for your team and further development.</p><em>Ongoing</em>'),
    # FAQ
    ('<h2>Häufige <span class="out">Fragen.</span></h2>', '<h2>Frequent <span class="out">questions.</span></h2>'),
    ('<summary>Wie lange dauert ein Projekt?</summary><p>Eine Website braucht meist zwei bis sechs Wochen. Eine einzelne Automatisierung ist oft in wenigen Tagen live. Den genauen Zeitplan bekommen Sie mit dem Angebot.</p>',
     '<summary>How long does a project take?</summary><p>A website usually takes two to six weeks. A single automation is often live within a few days. You get the exact timeline with the quote.</p>'),
    ('<summary>Brauche ich technisches Wissen?</summary><p>Nein. Wir übernehmen Einrichtung, Anbindung und Tests und zeigen Ihrem Team, wie alles funktioniert.</p>',
     '<summary>Do I need technical knowledge?</summary><p>No. We handle setup, integration and testing, and show your team how everything works.</p>'),
    ('<summary>Mit welchen Tools arbeiten Sie?</summary><p>Für Automatisierungen vor allem n8n, für KI-Funktionen Modelle wie OpenAI und Claude. Wir binden die Tools an, die Sie schon nutzen, zum Beispiel Google Workspace, Ihr CRM oder Instagram.</p>',
     '<summary>Which tools do you work with?</summary><p>Mostly n8n for automations, and models such as OpenAI and Claude for AI features. We connect the tools you already use, for example Google Workspace, your CRM or Instagram.</p>'),
    ('<summary>Sind KI-Automatisierungen DSGVO-konform?</summary><p>Wir planen jeden Datenfluss mit Ihnen, verarbeiten nur, was nötig ist, und wählen Anbieter und Serverstandorte passend dazu.</p>',
     '<summary>Are AI automations GDPR-compliant?</summary><p>We plan every data flow with you, process only what is needed, and choose providers and server locations to match.</p>'),
    # contact
    ('data-label="Kontakt"', 'data-label="Contact"'),
    ('<span class="idx">08 — Kontakt</span><h2>Sprechen <span class="out">wir.</span></h2><p>Erzählen Sie uns, was Ihnen Zeit kostet. Im Erstgespräch finden wir heraus, wo eine Website oder Automatisierung den größten Unterschied macht. Unverbindlich.</p>',
     '<span class="idx">08 — Contact</span><h2>Let’s <span class="out">talk.</span></h2><p>Tell us what costs you time. In a first call we find out where a website or an automation makes the biggest difference. No obligation.</p>'),
    ('<label>E-Mail<input', '<label>Email<input'),
    ('<span>Automatisierung</span>', '<span>Automation</span>'),
    ('<span>KI-Agent</span>', '<span>AI agent</span>'),
    ('<label>Nachricht<textarea name="nachricht" rows="3" placeholder="Wir beantworten jeden Tag 40 gleiche Anfragen per Hand."></textarea></label>',
     '<label>Message<textarea name="nachricht" rows="3" placeholder="Every day we answer the same 40 enquiries by hand."></textarea></label>'),
    ('Mit dem Absenden speichern wir Ihre Angaben, um Ihre Anfrage zu beantworten. Keine Weitergabe, kein Newsletter. Mehr dazu im <a href="datenschutz.html">Datenschutz</a>.',
     'When you send this, we store your details to answer your request. No sharing, no newsletter. Details in our <a href="/datenschutz.html" hreflang="de">privacy policy</a> (German).'),
    ('Anfrage senden <span>→</span>', 'Send request <span>→</span>'),
    ('Lieber erst selbst schauen? <a href="/website-check/">Website-Check in Sekunden</a> oder <a href="/ratgeber/">Ratgeber lesen</a>',
     'Rather look first? <a href="/en/website-check/">Check your website in seconds</a>, or see <a href="/en/white-label-automation/">how we work with agencies</a>'),
    # footer
    ('aria-label="Rechtliches"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a>',
     'aria-label="Legal"><a href="/impressum.html" hreflang="de">Legal notice</a><a href="/datenschutz.html" hreflang="de">Privacy</a>'),
    ('Nach oben ↑', 'Back to top ↑'),
]


def absolute_paths(html):
    # /en/index.html lives one folder down: point assets, fonts, scripts and styles at the site root
    for a in ('src="assets/', 'href="assets/', 'href="fonts/', 'href="app.js', 'src="app.js', 'href="style.css', 'url(fonts/', 'url(assets/'):
        html = html.replace(a, a.replace('"', '"/', 1) if '"' in a else a.replace('(', '(/', 1))
    return html


def translate(html):
    for de, en in PAIRS:
        n = html.count(de)
        if not n:
            raise SystemExit(f'i18n_en: German text not found, update PAIRS: {de[:90]!r}')
        html = html.replace(de, en)
    return html


def to_en(html):
    return absolute_paths(translate(html))


if __name__ == '__main__':
    open(sys.argv[2], 'w').write(to_en(open(sys.argv[1]).read()))
