# Maps, document callouts and "evidence" visuals for Berlin real-estate reels (coded pipeline: Remotion / MapLibre / SVG / D3)

Research date: 2026-12-07. Web pages only, no code downloaded or run. Legal points come from statutes, law-firm explainers and licence pages. None of this is legal advice.

## 1. Map data and licences: what can be used in a commercial reel, and what attribution is needed

### Takeaway
The cleanest stack is Berlin district boundaries from ALKIS (Datenlizenz Deutschland Zero 2.0, so no attribution is required), Natural Earth for any wider context (public domain), and, only if a street-level basemap is needed, OSM-derived tiles (ODbL). An OSM map that is a major part of a video needs a readable credit in a corner of the map, plus a credit in the description or end card. Avoid Mapbox styles for social video unless Mapbox confirms in writing: its public docs cover print and static images but not video, and commercial printing of Studio exports needs sales contact.

### Cited Findings
**OpenStreetMap (ODbL) in video**
- OSMF guideline: when an OSM map is a major part of a production, "the attribution should typically appear in a corner of the map", plus the end credits or description. The credit does not have to stay on screen during pans or zooms, but it must be visible "long enough to be read". — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- If the credit goes in the credits or description, the URL openstreetmap.org/copyright must be included. — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- Acceptable wording: "© OpenStreetMap contributors", or "Map data from OpenStreetMap" when OSM data is rendered in your own design. The credit must make clear the data is under ODbL, for example by linking to the copyright page. Legibility (font, size, contrast, position, time on screen) must be adequate, and WCAG is recommended. — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- If footage shows a third-party map that already carries OSM attribution, that attribution must not be digitally altered or erased. — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- The five-second fade rule applies to interactive maps and splash screens, not to video. The guideline sets no fixed time on screen for video. — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- ODbL allows commercial use, with attribution. — [OSMF Licence/Legal FAQ, via search summary](https://osmfoundation.org/wiki/Licence_and_Legal_FAQ)

**Berlin official geodata**
- "ALKIS Berlin Bezirke" ("Berliner Bezirksgrenzen, abgeleitet aus dem Alkis Datenbestand") is licensed under Datenlizenz Deutschland – Zero – Version 2.0 (https://www.govdata.de/dl-de/zero-2-0). Provider: Senatsverwaltung für Stadtentwicklung, Bauen und Wohnen Berlin. WMS endpoint: https://gdi.berlin.de/services/wms/alkis_bezirke. Record revised 2026-11-06 and published 2026-11-17. — [Geodatensuche Berlin record (WMS)](https://gdi.berlin.de/geonetwork/srv/api/records/ecb4fc8b-8bf0-326c-ba70-ab805e0c659f)
- A separate WFS record for ALKIS Berlin Bezirke (EPSG:25833) also lists DL-DE Zero 2.0, with no access restrictions. The INSPIRE geoportal lists WFS 1.0.0 / 1.1.0 / 2.0.0 under the licence ID "dl-zero-de/2.0". — [Geodatensuche Berlin (WFS)](https://gdi.berlin.de/geonetwork/srv/api/records/ced31d7d-353d-373a-b9a9-2251b9498bc0); [INSPIRE Geoportal](https://inspire-geoportal.ec.europa.eu/srv/api/records/61bd3084-c4b0-34e4-9a00-01daabb315f5)
- Not all Berlin geodata is Zero. Brandenburg data shown on the K5 map requires attribution under dl-de/by-2-0, and some LOR (planning area) datasets are credited under DL-DE BY 2.0. Check the licence on each dataset record. — [berlin.de Vermessungsämter](https://www.berlin.de/vermessungsaemter/geoinformation/artikel.675359.php); [FU Berlin blog post](https://userpage.fu-berlin.de/~nehemie/posts/2022-03-01/2022-03-01--Bezirke.html)
- A ready-made WGS84 GeoJSON of the Bezirksgrenzen, published by Technologiestiftung Berlin / ODIS, is referenced at https://tsb-opendata.s3.eu-central-1.amazonaws.com/bezirksgrenzen/bezirksgrenzen.geojson, with a dataset page on daten.odis-berlin.de. Not verified live; found through a third-party Gist. — [Gist (z3tt)](https://gist.github.com/z3tt/8781769f5ab88d613a3735d863e7e46a)
- rbb-data publishes Berlin LOR geometries on GitHub. — [rbb-data/berlin-lor](https://github.com/rbb-data/berlin-lor)

**Natural Earth**
- All Natural Earth raster and vector data is public domain. It may be used "in any manner", including modification and commercial distribution. Credit ("Made with Natural Earth") is suggested but not required. — [Natural Earth terms (mirror)](https://public.data.npolar.no/quantarctica/Quantarctica/Basemap/World/1st_ReadMe_NE_50m_Countries_Terms%20of%20Use%20Natural%20Earth.htm); [naturalearthdata.com/about](https://www.naturalearthdata.com/about/)

**Basemap tile providers**
- Mapbox's attribution docs cover static and print use only: credit it like a photograph, with the Mapbox logo plus "© Mapbox, © OpenStreetMap". The logo may not be restyled. Images from a Mapbox Studio print export need Mapbox attribution, and printing them "for any use" requires contacting Mapbox sales. Video, broadcast and advertising are not addressed; Mapbox says to contact support. — [Mapbox attribution docs](https://docs.mapbox.com/help/dive-deeper/attribution/)
- Mapbox ToS: map content belongs to Mapbox or its licensors, use is tied to "Licensed Applications" and Product Terms, and proprietary notices may not be removed. Video is not mentioned. — [Mapbox ToS](https://www.mapbox.com/legal/tos)
- OpenFreeMap (a free MapLibre style built on the OpenMapTiles schema with OSM data): the on-map credit is "OpenFreeMap © OpenMapTiles Data from OpenStreetMap". Its docs say print and video users must add the attribution themselves. No commercial restriction is stated. Offline/bulk downloads are capped at 3,000 tiles / 50 MB per download and 4 parallel requests, with a unique User-Agent. — [OpenFreeMap quick start](https://openfreemap.org/quick_start/); [OpenFreeMap ToS](https://openfreemap.org/tos/)
- OpenMapTiles itself asks for an on-screen credit of "© MapTiler © OpenStreetMap contributors". MapTiler's own hosted free data is limited to non-commercial and evaluation use. That is a different product, but don't confuse the two. — [OpenMapTiles terms](https://openmaptiles.org/terms/); [MapTiler data licence](https://www.maptiler.com/data/license)

### Inferences
- Best legal setup for district animations: draw your own SVG/Canvas map from ALKIS Bezirke (DL-DE Zero) with D3 projections and no tile basemap. No attribution is legally required. A small "Geodaten: Geoportal Berlin (dl-de/zero-2-0)" line in the caption is still good practice and builds trust.
- If street detail is needed (pins on a Kiez), render OSM-derived vector tiles (OpenFreeMap or self-hosted Protomaps/OpenMapTiles) in MapLibre. Burn "© OpenStreetMap contributors" (plus "© OpenMapTiles" for that schema) into a corner while the map is on screen, at least about 2 s and legible at 1080×1920, and repeat it in the post caption with openstreetmap.org/copyright.
- Keep the credit inside the 9:16 safe zone. A bottom-left corner above the platform UI overlay (roughly the bottom 15–20 % of a reel) is usually covered by captions and buttons, so a top corner or the area just above the caption band is safer. This is an inference; no platform source was checked.
- Price heatmap data must come from a source whose licence you have checked, for example the Berlin Gutachterausschuss Bodenrichtwerte (BORIS Berlin) or IBB Wohnungsmarktbericht figures quoted with a source line. The licences of these were not checked here.

### Gaps
- The exact Quellenvermerk wording for DL-DE Zero datasets: the licence requires none, and the record states none.
- The Mapbox Product Terms on video and social use were not readable here. Treat it as "ask Mapbox".
- The availability of the ODIS S3 GeoJSON and the exact WFS typename were not verified (no downloads allowed).
- Licences for Berlin price data (BORIS / Gutachterausschuss, IBB) were not researched.

## 2. Animation techniques: fly-to, district highlight, line draw, pin drop, 2.5D, GEOlayers-style results in code

### Takeaway
Pro explainers (Johnny Harris, Vox) build maps in After Effects, often with the GEOlayers plugin or Google Earth Studio, and finish them with desaturation, vignette, grain and mask reveals. Remotion's official MapLibre guide shows how to get the same result deterministically: drive the camera from the frame number, set interactive:false and fadeDuration:0, hold each frame until the map is idle, and render with --gl=angle --concurrency=1.

### Cited Findings
**How the creators do it**
- Johnny Harris's maps are made in After Effects, often with GEOlayers (a paid plugin sold on aescripts). Earlier work used Illustrator-prepared map assets. One map made for him is described as "created using Adobe After Effects and GEOlayers 3". — [aescripts: How Johnny Harris makes maps](https://aescripts.com/learn/how-johnny-harris-makes-maps); [aescripts: Making maps for Johnny Harris – Volcanoes](https://aescripts.com/learn/making-maps-for-johnny-harris---volcanoes) (pages returned 403; content known from search snippets only)
- Harris-style mask reveal: shape animation reveals the map, and the shape is scaled to mimic a zoom-out. — [Adobe Community thread](https://community.adobe.com/t5/after-effects-discussions/how-does-johnny-harris-do-this-mask-reveal-animation-in-after-effects/td-p/15191636)
- Vox-style recipe: storyboard; start close on the target and slowly pull out; animate in Google Earth Studio and export tracking data; attach flags as 3D precomps to tracked nulls; reveal with animated masks; desaturate the map; add a Lumetri vignette; apply Posterize Time at 10 fps for a choppy, period feel; overlay 16 mm grain in Overlay mode at 35 % opacity. — [No Film School](https://nofilmschool.com/how-create-vox-style-map-animations-after-effects)

**Coded equivalent (Remotion + MapLibre)**
- Map options: `interactive: false`, `fadeDuration: 0` (no built-in label/tile fades), `attributionControl: false` (then add the credit yourself), and `canvasContextAttributes: { preserveDrawingBuffer: true }`. Hold the render with `useDelayRender()` until the map's `load` and `idle` events fire. Don't call `map.remove()` in cleanup. — [Remotion: Map animations](https://www.remotion.dev/docs/maps)
- Camera: progress = `interpolate(frame, [0, dur-1], [0,1])`, clamped, with `Easing.inOut(Easing.cubic)`. Each frame takes a point with `turf.along` on a camera route and a target route, then calls `map.calculateCameraOptionsFromTo(cameraLngLat, altitude, targetLngLat)` and `map.jumpTo(...)`, then waits for `once('idle')`; `triggerRepaint()` makes sure idle still fires. For a zoom-out → travel → zoom-in move, animate altitude separately from travel progress. — [Remotion: Map animations](https://www.remotion.dev/docs/maps)
- Line draw: slice the route each frame with `turf.lineSliceAlong(route, 0, max(0.001, len*progress))` and call `source.setData()`. Use `turf.greatCircle` for long arcs and a plain 2-point LineString for straight lines. Example style: line-width 5, round caps and joins. — [Remotion: Map animations](https://www.remotion.dev/docs/maps)
- Markers in the example: circle radius 40, fill #FF4444, white 4 px stroke; labels as a symbol layer with text-size 50 and a black halo of width 2. — [Remotion: Map animations](https://www.remotion.dev/docs/maps)
- Render with `npx remotion render <id> out.mp4 --gl=angle --concurrency=1` (GPU via ANGLE, single concurrency for WebGL). — [Remotion: Map animations](https://www.remotion.dev/docs/maps)
- `continueRender()` must be called within the timeout (default 30 s, configurable), or the render fails. Don't create a new delayRender handle on every React render. — [Remotion delayRender docs](https://www.remotion.dev/docs/delay-render)
- The official Remotion MapLibre example uses the public OpenFreeMap style, so no token is needed. — [Remotion maps (search summary)](https://www.remotion.dev/docs/maps)

### Inferences (recipes for the VANA pipeline, not externally sourced)
- **Zoom into a Bezirk without WebGL:** load the ALKIS Bezirke GeoJSON and project it with `d3.geoMercator().fitExtent()` (or `geoTransverseMercator`, since the source CRS is EPSG:25833 / UTM33). Animate a projection or an SVG `viewBox` from all of Berlin to the fitted bounds of the target Bezirk with cubic or expo in-out over about 0.8–1.2 s. This is fully deterministic and matches the flat paper-map look better than tiles.
- **District highlight:** the other 11 districts go to about 15–25 % opacity or desaturate. The target district gets the brand accent fill, rises with a slight scale (1.02–1.04) and drop shadow (the 2.5D "lifted piece of paper" look), and its outline is drawn using `stroke-dasharray`/`stroke-dashoffset` over about 0.6 s.
- **Pin drop:** pins start about 40–80 px above their point, fall with a spring (Remotion `spring()` with moderate damping), get a small shadow ellipse that grows on impact, and are staggered 3–5 frames apart (at 30 fps). Align each drop with the spoken keyword or an SFX tick.
- **2.5D tilt:** in MapLibre, interpolate `pitch` (0→45–60°) and `bearing` along with zoom. In SVG, use a CSS `perspective` + `rotateX(25–40deg)` on the map group, plus extruded side faces (a duplicated, darker shape offset by 6–10 px) for a "paper cut-out" thickness.
- **Price heatmap:** a choropleth per Bezirk or LOR from a sequential single-hue palette (5–7 classes), with a legend showing € /m² and the source + date always on screen. Fill districts one after another in rank order to tell the story, instead of all at once.
- **Grain and texture on top:** overlay a looping paper or grain texture you own or that is CC0 at 20–35 % opacity (Vox uses 35 % 16 mm grain). Optionally step-time the map layer at 12 fps for a hand-made feel while captions stay at the full frame rate.

### Gaps
- Johnny Harris's own "How I Make My Maps" breakdown (aescripts / Patreon) could not be read (403), so his exact layer stack and textures are unconfirmed.
- No sourced design values (durations, easing curves) from Vox, Wendover or Economics Explained themselves were found. The values above are practitioner inferences.
- MapLibre terrain/3D-building determinism in headless Chrome was not checked.

## 3. Document and screenshot callouts: legal limits and safer alternatives

### Takeaway
Law text (GEG, BauGB, KfW-related statutes) is public domain under §5 UrhG, so it can be re-typeset and highlighted freely. Screenshots of newspaper articles or KfW web pages in a promotional reel are risky. §51 UrhG quotation requires a genuine "Zitatzweck" (an inner link to your own argument), and German courts have rejected quotes used purely for advertising. The KfW logo is restricted and protected as a trademark. The safe pattern is to re-typeset short factual statements and law excerpts in your own design, with a visible source line, and not show logos or publisher layouts.

### Cited Findings
- **§5(1) UrhG:** laws, ordinances, official decrees and announcements, court decisions and officially written headnotes have no copyright protection. — [gesetze-im-internet.de §5 UrhG](https://www.gesetze-im-internet.de/urhg/__5.html)
- §5(2): other official works published in the official interest are also free, but the ban on alteration (§62) and the source requirement (§63) still apply. Private standards such as DIN and VDE stay protected even when a law refers to them. — [lexetius §5 UrhG](https://lexetius.com/UrhG/5,1); [Bundestag WD 10-045-20](https://www.bundestag.de/resource/blob/817174/WD-10-045-20-pdf-3-.pdf)
- **§51 UrhG quotation:** the quote must support your own content, such as an argument or explanation; "illustrating a page or promoting a product does not qualify". It must be marked as a quote, used unchanged, and carry a full source citation under §63. Attribution alone does not make a use lawful. — [IT-Recht Kanzlei: Zitat & Urheberrecht](https://www.it-recht-kanzlei.de/zitat-urheberrecht.html)
- Case law: BGH I ZR 42/05 (quotes must link to the quoter's own thoughts); BGH I ZR 212/10 "Blühende Landschaften" (purely illustrative use lacks the inner link); LG München 21 O 7543/12 (a bookseller using newspaper reviews for sales promotion infringed copyright); OLG München 29 U 1004/14 (product promotion alone does not justify a quote). — [IT-Recht Kanzlei](https://www.it-recht-kanzlei.de/zitat-urheberrecht.html)
- Short texts are protected only if they have individual character ("kleine Münze"). A generic sentence is not protected. — [IT-Recht Kanzlei](https://www.it-recht-kanzlei.de/zitat-urheberrecht.html)
- "There is no general right to copy excerpts of other people's works": a quotation purpose is always required. Copying news-agency material without engaging with it is not protected. — [Ferner Alsdorf: Zitatrecht §51](https://www.ferner-alsdorf.de/urheberrecht-das-zitatrecht-nach-%c2%a751-urhg-zitierfreiheit-zitatzweck-rechtsanwalt/)
- **Press publishers' right (§87f/§87g UrhG, 2021):** "the use of individual words or very short excerpts" of a press publication is excluded. Publishers had pushed for a three-word limit in the draft. No ruling on whether a headline counts as a "very short excerpt" was found. — [gesetze-im-internet.de §87g](https://www.gesetze-im-internet.de/urhg/__87g.html); [LTO](https://www.lto.de/recht/hintergruende/h/leistungsschutzrecht-urheber-presse-verlag-textausschnitte-snippets/print.html)
- **KfW:** "Das KfW-Logo wird sehr restriktiv eingesetzt". Unauthorized use "kann markenrechtliche Konsequenzen nach sich ziehen". The logo must be requested through the press office with a stated purpose. Photos from the KfW image archive are free to use with a copyright notice. — [KfW Partnerportal Logos](https://www.kfw.de/partner/KfW-Partnerportal/Handwerksbetriebe/Arbeitshilfen-Service/Werbemittel/Logos-Links/index.jsp); [KfW Logo press page](https://www.kfw.de/KfW-Konzern/Newsroom/Pressematerial/Grafiken-und-Bilder/KfW-Logo/); [KfW Bildarchiv terms](https://www.kfw.de/%C3%9Cber-die-KfW/Newsroom/Pressematerial/Grafiken-und-Bilder/Bildarchiv/Bildarchiv.html?doi=kfw-dam-274231)

### Inferences
- **Green light:** re-typeset statute text (e.g. a GEG paragraph) in a paper-document mock-up. Show "§ 71 GEG" with a highlighter sweep and cite "Quelle: gesetze-im-internet.de". Keep the wording unchanged, since §62/§63 logic is good practice even where §5(1) applies.
- **Yellow (low-risk alternative):** for a news fact, write the claim in your own words on your own card ("Bauzinsen steigen auf X % – Quelle: [Outlet], [Datum]"). Facts are not protected, while layout, photos and the masthead/logo are, the logo also as a trademark. Avoid copying long headlines verbatim. If you quote one, keep it very short, put it in quotation marks with the source, and make it the subject of your own commentary.
- **Red:** full screenshots of a newspaper article with its masthead and photo, or of KfW pages with the logo, in an ad or lead-gen reel. This fails the §51 Zitatzweck test in advertising (LG/OLG München line), may touch §87f, and the KfW logo use risks trademark claims. Also avoid anything suggesting an endorsement by KfW or a newspaper (UWG misleading-advertising risk; not researched in depth).
- **KfW programmes:** name the programme in plain text ("KfW-Programm 261 / BEG") and redraw the key conditions as your own table, with the source and date, instead of showing a screenshot.
- **Highlight/zoom design values (practitioner defaults, unsourced):** marker sweep left→right over about 8–12 frames with an ease-out; marker colour at about 35–50 % opacity in multiply blend so the text stays crisp; marker height about 1.1× the x-height, with slightly rough or torn edges for the hand-made look. Push in to 1.3–1.8× on the highlighted line over about 0.6–0.9 s, dim the rest of the page to about 40 % or blur it 4–8 px, and hold for at least 1.5 s so a 9:16 viewer can read it. Body text on the card should be at least 42–48 px at 1080 width.

### Gaps
- No German ruling specifically on screenshots of headlines in social-media advertising was found.
- The trademark aspect of newspaper mastheads in reels and the UWG implications were not researched.
- The exact final threshold for "sehr kurze Auszüge" in §87g is not defined in the sources found.

## 4. Collage and paper-texture styles, 2025–2026, and keeping them premium

### Takeaway
Trade and vendor sources agree that cut-out craft, torn paper, grain and mixed-media collage are a leading 2026 motion style, a "crafted" reaction to glossy AI-generated content. Evidence is narrative from vendors, not measured adoption. To keep it premium, use restraint: a limited palette, one or two textures, real photos, and clean typography on top.

### Cited Findings
- GraphicDesignJunction calls cut-out craft animation one of 2026's most creative motion styles, suited to explainers, education and brand storytelling. It describes the year as favouring grit, grain, paper edges and tape lines over glossy polish, and treats mixed-media collage (photo + video + illustration + texture + type) as a key trend. — [GraphicDesignJunction: Video & motion trends 2026](https://graphicdesignjunction.com/2026/01/video-and-motion-creative-trends-2026/)
- Videobolt: digital motion has become visually flat, so designers add texture back; torn-paper looks fit this "crafted content in the age of AI" shift. — [Videobolt: Motion graphics trends 2026](https://blog.videobolt.net/post/top-motion-graphics-trends-2026)
- Creative Bloq names "texture, warmth and tactile rebellion" as the big 2026 graphic design trends. — [Creative Bloq](https://www.creativebloq.com/design/graphic-design/texture-warmth-and-tactile-rebellion-the-big-graphic-design-trends-for-2026)
- Pixlr and Creative Market describe handmade, scrapbooked and "clutter/haptic" aesthetics. — [Pixlr blog](https://pixlr.com/blog/handmade-scrapbooked-and-dopamine-bright-the-design-trend-bringing-back-the-human-touch/); [Creative Market](https://creativemarket.com/blog/texture-haptics-and-clutter-aesthetics)
- Caveat: most sources are tool vendors (Adobe, Picsart, Pixlr, Envato, Videobolt) with commercial interests. — (assessment of the sources above)

### Inferences (premium rules for VANA)
- One paper stock per video (an off-white, warm, uncoated look), one grain layer, and at most one tape or torn-edge motif. Too many textures look like a "scrapbook template".
- Keep the brand palette (60/30/10) and use the accent only on the subject of the sentence, such as the highlighted district or number.
- Use real high-quality photos, cut out with a slight white paper border and a soft shadow. This matches the user's existing preference for real Pexels photos over emojis, a fact from memory: feedback_reel_photo_inserts.
- Texture sits under the type; typography stays crisp vector (Poppins / house font) and never gets distressed, so it stays readable.
- Motion: step-time the paper elements at 12 fps and keep the camera and captions at 30/60 fps. Small rotations (±1–3°) and slight overshoot springs sell "hand-placed" without looking cheap.
- Source textures only from assets you own or CC0 (or shoot your own paper scans with a phone). Licences of texture packs were not researched.

### Gaps
- No independent data (views, retention) shows that collage outperforms flat motion for real-estate content.
- How Economics Explained and Wendover build their visuals specifically was not documented in the sources found.
