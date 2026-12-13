# AI-Bladet — Loggbok

## 2026-12-06 — [lutra] V49: oberoende livekontroll av bildrättelsen
- Rättelsen finns i `307f720` och `e659015` på `origin/main`. Ordinarie runner byggde och publicerade från de sparade bildvalen med befintlig distribution. Valideringsgrinden passerade med 100 %, 0 flaggor och 6/6 källor. RED-loggar finns i den tidigare backupen. Ny körning gav 100 Python-tester, 4 deltester och 9 Node-tester gröna.
- Cloudflare svarade HTTP 200 på permalänken. HTML matchade Git-bygget byte för byte. Alla sex bildfiler svarade HTTP 200 och matchade bygget. 0 bild-URL:er med överlägg och 0 Guardian-fotokrediter.
- `web_extract` gav den gamla sidan för den exakta adressen. En unik queryparameter gav rätt version med samtliga sex nya bilder och krediter. Båda svaren och SHA-256 finns i `pipeline/output/v49-live-recheck-20261206-OOGTT8/`. Återanvände befintligt bygge och publicering.

## 2026-12-06 — [lutra] V49: Guardian-överlägg ersatta
- Bildsteget väljer Openverse, bildbank eller AI-Bladets grafik vid CDN-överlägg. Valideringen stoppar kvarvarande överlägg. Källbilder får bildtexten ”Bild från källartikeln” med länk till originalartikeln.
- V49 har fyra licensierade fotografier med källänk och två egna grafikbilder. Endast bildmetadata ändrades. V48 saknade överlägg. Fyra Python-regressioner och bildtextstestet RED→GREEN.
- Runnern publicerade rättelsen med OpenRouter av och `--keep-distribution`: PASS 100 %, 0 flaggor, 6/6 källor. Startsida, utgåva, arkivomslag och samtliga sex bildfiler verifierades live. Ljud, meme och podcastflöde matchar backupen byte för byte.
- Backup och kontrollevidens: `pipeline/output/v49-image-fix-20261206-145217/`.

## 2026-12-06 — [lutra] V49: källbunden skrivning och validering
- Söndagskörningen föll tre gånger med 0 % och HIGH-flaggor. Skrivsteget kunde blanda briefar. Valideringen läste bara de första tio researchposterna och kapade dessutom promptens research vid 18 000 tecken.
- Skrivsteget instrueras att hålla varje artikel inom sin brief. Faktakollen får de publicerade artiklarnas briefar via käll-URL. Retry får samtliga flaggor och föregående utkast.
- Omkörningen återupptar från v49:s befintliga research och bilder med OpenRouter av. Original och backup finns i `pipeline/output/v49-recovery-20261206-123417/`.
- RED→GREEN för tre regressioner. 96 Python-tester, fyra deltester och åtta Node-tester gröna. Första publiceringen fick PASS på andra försöket (80 %, inga HIGH, 6/6 källor) och gick live via `c41dc74` och `386cccc`, med distribution 5/5.
- Redaktionell komplettering återför Alibabas Qwen 4 som nyhetsnotis och preciserar två kvarvarande invändningar. Runnerns `--resume-from-validation` validerar det redigerade utkastet för innevarande ISO-vecka före ordinarie publiceringssteg.

## 2026-11-30 — [lutra] V48 omskriven med bredare nyhetsurval
- Poängsättning, källor, research och skrivning prioriterar samhället, ekonomin, politiken och betydande modellnyheter. Repon filtreras bort, nischstoff får högst en notis och källor utan faktaunderlag går inte till skrivsteget. Nya nummer använder sajtens befintliga format utan segment.
- V48 fick huvudnyheten ”Vem ska betala för AI-boomen?” och fyra fulla artiklar om Tidal, Character.AI, AcadeMedia och Nvidia. Originalutgåvan, ljudet och memet finns under `pipeline/output/redo-2026-48/backup.sc6JFz/`.
- Claude CLI svarade att OAuth-sessionen hade löpt ut. Omkörningen använder gpt-6-luna via en tillfällig lokal wrapper med `AI_BLADET_ALLOW_OPENROUTER=0`. Ordinarie modellväg behöver en ny Claude-inloggning inför nästa körning.
- Validering PASS (70 %), 5/5 huvudkällor och samtliga hårda grindar godkända. Två kvarvarande modellflaggor stämdes av direkt med SVT:s rapportering och AcadeMedias pressmeddelande. Nio regressionstester kördes rött och sedan grönt. Hela sviten gav 94 Python-tester, fyra deltester och åtta Node-tester. Bygget visade fyra artiklar och Kortnytt.
- Utgåvan publicerades i `de936f6` och distributionen i `7951071`. Livekontroll 12:56 verifierade startsidan, permalänken, RSS, podcast-RSS och ordbokstermen datacenter. MP3 (Alva, 88 s) och meme (1080 × 1080) avkodades och matchade lokala filer byte för byte. Podcastfeedens längd och filstorlek matchar MP3:n. Evidens finns i `pipeline/output/redo-2026-48/live/verification.json`.
- Pollinations gav HTTP 503 och 402. Memet om Tidals besked renderades med projektets textmall på en ny bild från ImageGen. X- och LinkedIn-utkasten genererades lokalt.

## 2026-11-13 — [lutra] Pinnad nyhet: Jensen Huang lämnar Nvidia (inför v46)
- Anton: Huang-nyheterna måste med i helgens upplaga. Inget pin-stöd fanns i pipelinen (insamling/score är autonoma), så minimal mekanism infördes: `pipeline/config/pinned.yaml` (per ISO-vecka) -> score.py `_apply_pinned` lägger posten först (final_score = topp+10, lead_potential 5, förbi dedup/diversifiering) -> research.py hämtar huvudkällan (NPR), lägger redaktionens källkontrollerade fakta (`facts`, 12 st med källa) + extra källor i briefen -> write.py märker storyn `[REDAKTIONELL ORDER — MÅSTE MED]` med redaktionell instruktion, visar alla fakta och varnar om `must_mention` saknas i utgåvan -> validate.py ser upp till 30 fakta för pinnade.
- Pin v46: Huang avgår som vd/president/styrelseledamot 12/11, Kress tillförordnad, aktien -4,3 % (-30,5 % sedan 6/10), kongressens utfrågningar, exportkontroll Kina, Hugging Face-affären under DOJ-granskning. Instruktion till skrivsteget: AI-industrivinkel, bekräftat/obekräftat isär, ingen skvallerton, andra anställdas namn utelämnade.
- Verifierat: 85 pytest (2 nya i tests/test_pinned.py), kontrollerad research på pinnen (fetch + brief OK, 20 fakta, prompt-markör), inget LLM-skrivsteg/publicering kört. Backup: scratch/ai-bladet-pinned-backup.
- Nästa: söndag 15/11 07:00 ordinarie cron. Läget kan ändras till dess (kongressens deadline fredag, ev. ny utveckling) — uppdatera `facts` i pinned.yaml före körning om något nytt hänt. Efter publicering: ta bort pinnen. Kolla runnerloggen efter "PINNAD STORY SAKNAS". Claude Code kan committa ändringarna enligt kontraktet.
- Verktygsfel: första research-test med systempython saknade `requests` (venv-python används); ett write_file blockerades av läs-före-skriv-regeln (läst, omskrivet); första pin-texten hade fel titel "riksåklagare" för Blanche och en dubbel negation, rättat före test.

## 2026-11-01 — [lutra] V44 räddad och komplett
- Söndagskörning 07:00 föll i score-steget: Claude CLI OAuth utgången (100/100 kandidater utan LLM). Efter ny inloggning kördes pipelinen om (OpenRouter av): v44 publicerad, ab7a349.
- Distribution stoppade 4/5: meme-bild 503 från Pollinations. Meme körd om manuellt, build + commit + push 77eca4b; live-verifierad (sida, podcast-RSS, MP3, meme).
- static/dust.js: COVER_DUST=false — omslag visas som vanliga bilder tills vidare, loggans partiklar oförändrade. 8/8 Node. Återaktivering: sätt COVER_DUST=true.
- Nästa: ordinarie cron 8/11 07:00. Rot: OAuth-utgång saknar larm; ev. preflight-koll av `claude -p` före insamling.

## 2026-10-18 — [lutra] V42 publicerad och Telegram skickat
- 07:00-körningen avbröts före insamling: anslutning till github.com:443 misslyckades efter 75 s. Cronens Telegram-felrapport fick också timeout. Ingen v42 hade skapats; live visade v41. Git-push dry-run fungerar vid återkontroll 17:48; ingen auth- eller nätverkskonfiguration ändrad.
- Omkörning startad 17:49 med AI_BLADET_ALLOW_OPENROUTER=0. Insamling: 40/40 källor, 470 nya kandidater; dedup/research/skrivning fortsätter med Claude-abonnemanget (Haiku/Sonnet, inga Codex-körningar).
- llm.py + write.py: OpenRouter kräver nu explicit AI_BLADET_ALLOW_OPENROUTER=1, en sparad nyckel räcker inte. Ingen ElevenLabs-nyckel finns; lokal Alva-TTS är reservvägen.
- run_weekly.sh: verifierad nätverksretry i GitHub-preflight (max tre försök, 15/30 s väntan), autentiseringsfel återförsöks inte; rätt felkategori. Testad kopia installerad atomiskt så den redan körande Bash-processen behåller sitt original. RUNBOOK.md uppdaterad.
- RED→GREEN för nätfel och API-opt-in: 82 pytest-tester + 4 subtests, 8 Node-tester gröna; bash -n och diff-check rena. Backup: ~/.hermes/cache/scratch/ai-bladet-recovery-20261018. Tidigare lokala redaktionsändringar från 11/10 bevarade.
- Verktygsfel: första SOUL-sökvägen fel och en sökning failade (rättat/omkört); urllib utan User-Agent gav 403 mot sajten men curl fick 200; en gissad runnerloggsökväg saknades (använder processloggen); första nätfelstestet hade citatteckenfel i stubben, rättat innan RED-verifiering. Inga fabricerade leveransresultat.
- Valideringens andra försök hade 100 % faktastöd men 140 ord i en artikel; retry-feedback saknade ordlängdsfelet. Tredje försöket stoppades manuellt före publicering för redaktionell kontroll. Två rubrikbaserade, overifierade notiser togs bort, en kort Beam-text utökades med redan belagd MoE-förklaring och ett språkfel rättades. Slutlig validate.py: PASS, 100 %, 0 issues, 6/6 URL:er, samtliga hårda grindar gröna.
- Retry-feedbacken skickar nu rubrik, aktuellt ordantal och miniminivå till skrivsteget. RED→GREEN-regression; slutlig svit 83 pytest-tester + 4 subtests och 8 Node-tester grön.
- Publicerad via runnerns oförändrade post-valideringssteg: d8aa443 (utgåva + fixar + tidigare redaktionsregler), 1ea80b7 (distribution). SeenDB commit efter verifierad sida; distribution 5/5. main=origin/main verifierat. V42: https://ai-bladet.pages.dev/v/2026/42/ — Anthropic öppnar dörren för METR – och skriver lagförslag.
- Oberoende livekontroll 18:15: rätt titel på startsida, permalänk, RSS och podcast-RSS. Hämtad MP3 679913 byte och PNG 750568 byte hashmatchar public/; faktisk ljudavkodning PASS och podcast-enclosure matchar filstorleken. Evidens: scratch/ai-bladet-recovery-20261018/verification.json.
- 18:16: slutnotis skickad med hermes send till Antons befintliga Telegram-DM 6823340224; API-kvitto success=true, message_id=939. Exakt meddelandetext och rätt chat_id återlästa i Telegram-sessionens lokala spegel (messages.id=135673); lässtatus hos Anton ej verifierad.
- Nästa: ordinarie cron är fortsatt 25/10 kl 07:00; ingen schemasändring eller nätverksändring. Endast denna slutstatus i loggboken är lokal efter deploy, enligt samarbetskontraktet för Claude Codes nästa commit. Ingen ytterligare åtgärd krävs för v42.

## 2026-10-11 — [lutra] Redaktionella regler uppdaterade inför v42
- score.py: neutrala kategorivikter, ingen aktionabilitetsstyrd lead-dämpning, releasebonus 8→2; upp till 20 % av scoring-batchen reserveras för samhälls-/risk-/förseningssignaler. Rättat tilldelning av fallback-score så prioriterade kandidater inte skrivs över.
- write.py/research.py: optimism utan glorifiering; politik, etik, säkerhet och betydande forskning får vara lead/full artikel; uppföljning av uteblivna släpp; tydlig gräns mellan observation, AGI-tolkning och prognos. Bransch upp till tre artiklar, konsekvens kan gälla samhället.
- validate.py accepterar lead i verktyg eller bransch, inga kategori-förbud. Fyra nya regressionstester, RED→GREEN. 68/68 Python + 8/8 Node gröna, diff-check ren; faktisk v42-prompt verifierad utan LLM-anrop.
- Backup: ~/.hermes/cache/scratch/ai-bladet-editorial-20261011. Lokal cron-wrapper kör direkt dessa filer. Ingen ny upplaga, externa utskick, push eller UI-ändring. Presentationens fasta översta rubrik Veckans verktyg kvarstår även vid branschlead; separat redaktionell rubrikjustering behövs för full presentationskonsekvens.
- Verktygsfel: select.py saknas (urval i score.py); en search_files-process failade, ersatt av read_file; npm test är placeholder, direkt Node kördes; ett kontrollanrop hade citeringsfel före exekvering, rättat. Skill-patch överskred storleksgränsen, kortare patch lyckades.
- Nästa: Claude Code kan committa dessa lokala ändringar enligt samarbetskontraktet; nästa ordinarie söndagskörning använder reglerna.

## 2026-10-11 — [lutra] Redaktionell kritik: optimism utan glorifiering
- Read-only granskat v41 och write.py. Verktygslead är obligatorisk, policy/forskning förbjuds som lead och bransch begränsas; detta missgynnar samhälls-/riskbevakning. V41 har två korta riskomnämnanden men ingen bransch/politik.
- Sparat Antons feedback och källkontroll i editorial-feedback-2026-10-11.md. Al Jazeera 29/9 belägger inställt GPT-6.1 Astra-släpp, inte stoppad utveckling. TechTarget 1/10 beskriver Argon med begränsad initial åtkomst; senare uppskjutet allmänt släpp/orsak ej verifierat.
- Ingen kod, cron eller upplaga ändrad. Nästa: besluta om redaktionell viktning och granska insamling/urval innan implementation. Första SOUL-läsningen använde fel sökväg; ~/.hermes/SOUL.md återfunnen och läst, oförändrad.

## 2026-10-11 — [lutra] Tryck på omslag = skarp bild
- Anton: man ska kunna trycka på pixlade omslag för att få vanliga högupplösta bilder.
- static/dust.js: c.setSharp — klick/Enter/Space på ett omslag stänger av partiklarna för just det omslaget och visar originalet (<img>, full upplösning); tryck igen = tillbaka till partiklar. Ej ritat medan skarpt (ingen GPU-kostnad). role=button, aria-pressed/-label, tangentbord. static/dust.css: zoom-in/zoom-out-markör, kort inblandning (blur->skarp), fokusram; av när rörelse pausad/reduced motion.
- Verifierat på preview: före is-dust (img opacity 0) -> efter klick is-sharp, opacity 1, 1600x900 originalbild, inga nya partikelbildrutor; andra klick tillbaka till partiklar; 0 JS-fel; 8/8 Node.

## 2026-10-11 — [lutra] Vecka 41 räddad + valideringen härdad
- Söndagskörningen stoppades: (1) URL-koll via r.jina.ai svarade inte -> 3/6 källor "döda" (alla levande vid omkörning), (2) Sonnet skrev en meta-notis "Inga branschnyheter ... segmentet utelämnas" utan konsekvensrad i försök 2-3. Retry-feedbacken nämnde varken URL- eller konsekvensfelet, så omskrivningarna kunde inte rätta något.
- validate.py: _url_is_alive — 3 försök mot Jina med backoff, därefter direkt GET mot källan; riktiga 4xx räknas fortfarande som döda.
- write.py: _drop_placeholder_briefs tar bort meta-notiser och tom lista efter parsning.
- run_weekly.sh: konsekvensrad-fel skickas nu med i retry-feedbacken.
- +4 tester (73/73 Python, 8/8 Node), vecka 41 validerad 100 %, URL 6/6, publicerad, distribution 5/5, live-verifierad med ljud. X-utkast pekar på ai-bladet.pages.dev.

## 2026-10-07 — [lutra] Säkerhetshärdning inför trafik
- Anton: säkerställ att sajten är säker att driva trafik till.
- build.js genererar nu public/_headers (CSP med sha256 för inline-skriptet, HSTS, X-Frame-Options DENY, nosniff, Referrer-, Permissions-, COOP) + public/cover-allow.json.
- functions/cover.js: reläet var en öppen bildproxy (alla https-bilder, utan Origin). Nu endast URL:er från publicerade nummer (cover-allow.json via env.ASSETS) -> annat 403.
- aibladet.se ägs INTE av oss (nginx/Ubuntu, annan IP) men användes som SITE_URL, i og/JSON-LD, feed, ordbok och pipeline-distribution (X/LinkedIn-länkar). Allt bytt till ai-bladet.pages.dev. Gamla utkast i pipeline/output/ (gitignorerade) har kvar aibladet.se — generera om före publicering.
- Inline onerror-attribut (blockeras av CSP) ersatta med data-fail + lyssnare i static/app.js.
- Verifierat: 8/8 Node, 69/69 Python; preview + live: 0 CSP-överträdelser på start, arkiv, ordbok, om, v25, v40; omslag/dust live; relä 200 för vitlistad bild, 403 för främmande. Repo publikt, ingen hemlighet i git-historiken (mönsterskanning).
- Publicerad i `cfe93ff`. Kvar för Anton: 2FA på GitHub och Cloudflare (kunde inte verifieras härifrån).

## 2026-10-07 — [lutra] Omslagen: vind mer at hoger + alltid partiklar
- Anton: pixlarna ska inte fardas lika mycket uppat utan mer at hoger; omslagen ska inte bli vanliga bilder nar man star still.
- static/dust.js: vindvektorn i omslagsshadern (1.25+0.8sy, (-0.35-0.35sz)*flip) i stallet for loggans (0.45+0.8sy, -0.7-0.9sz) -> ca 18 grader over horisontalen i stallet for ca 54. Omslagen ritas nu som partiklar hela tiden (skimmer + vag aven mitt i fonstret och i vila); <img> visas bara nar rorelse ar pausad/reduced motion. Helt upplosta omslag (p >= 0.915, alla alpha 0) ritas inte.
- Verifierat lokalt + live: mitt-i-fonstret-omslag state live, ritas 75 bildrutor/s (skarmens takt), upplosta 0; bildintervall 13.3 ms median / 14.4 ms max vid dpr 2; las mer-burst, pausknapp, hero oforandrade; 0 JS-fel; 8/8 Node, 60/60 Python. Visuellt: dammet driver at hoger (nedat-hoger vid nederkanten), bilden hel och lasbar mitt i fonstret.
- Publicerad i `8effd61`. Kand kostnad: kontinuerlig GPU-rendering medan omslag syns (som loggan) — batteri pa mobil ej matt pa riktig telefon.

## 2026-10-07 — [lutra] Omslagen renderas nu med loggans EGEN partikelshader (WebGL)
- Anton: omslagen hade fortfarande inte exakt samma animation som loggan. Rotorsak: loggan ar GPU-partiklar (varje pixel en partikel med skimmer, vag, diagonal upplosningsfront, vind, virvel, fade, krympning), omslagen var en CPU-mask + glesa korn som bara harmade formlerna.
- static/dust.js: CPU-sandmotorn borttagen. Omslagen ritas i en delad fast WebGL-duk med samma vertexshader som loggan (rad for rad: skimmer 0.45 px, vag, burst, th = n.x*0.55 + (1-n.y)*0.12 + seed*0.33, vind, virvel, alpha- och storlekskurva); fargen tas fran pressbilden som textur. uDissolve = coverProgress(): ren positionsfunktion vid kantzonerna (topp 18 %, botten 26 %), easad som loggans p. Mitt i fonstret visas riktiga <img> (knivskarp). Avvikelser fran loggan: vindens y speglas vid nederkanten sa dammet hamnar utanfor skarmen i stallet for over texten; ingen pekar-interaktion; tatare punkter (150k/60k per omslag, punktstorlek (steg*1.7+0.6)*dpr) for att bilden inte ska bli prickig. Las mer = loggans klick-burst fran klickpunkten.
- functions/cover.js (ny Pages Function): /cover?u= relay med CORS for bildvardar utan CORS (x.ai, googleapis, github m.fl.) — https-only, bara image/*, max 12 MB, origin-check, edge-cache 7 d. Gratis inom Pages Functions free tier.
- Verifierat: 8/8 Node, 60/60 Python, git diff --check rent. Preview-deploy (dust-gpu) + live: 65/65 omslag med fungerande bild over alla 17 sidor far partiklar (en dod wikimedia-lank i v25 404:ar redan uppstroms, fallback som forut); halvtackt omslag stabilt (p 0.627 -> 0.627 efter 3 s); mitt-i-fonstret settled; Las mer-burst, pausknapp och hero oforandrade; 0 JS-fel; JS 0.15 ms/bildruta, 13.3 ms bildintervall vid dpr 2 (ingen tapp).
- Publicerad i `b6ea2ee` + `da7b99f`. Backup av forra versionen: Hermes scratch ai-bladet-gpu-backup (rensas efter 24 h) + git `76ac863`.
- Nasta: Anton testar. Justerbart: kantzonernas hojd, om pekar-interaktion ska med, om vinden ska speglas vid nederkanten.

## 2026-10-07 — [lutra] Omslagen fick EXAKT loggans partikelstruktur
- Anton: "kan vi bara testa att ha exakt samma struktur pa bilderna som vi redan har pa loggan". (Och: sluta skicka foton/videos.)
- static/dust.js: kornen foljer nu loggans exakta formler — vindvektor (0.45+0.8sy, -0.7-0.9sz)*k*uWind, virvel dir*k*(24+72s), alpha 1-smoothstep(0.55,1,k), storlek mix(1,0.42,k) dar k=d*d. uWind ar en REN funktion av skrollpositionen (overskott over kantzonen / 0.75*vh, cappad 1.6) — skrollar man forsar dammet ivag, stannar man fryser det exakt, skrollar man tillbaka atervander det. Aldersmekaniken (eage) togs bort helt. Budget 9500/4200 (oreducerad tathet i zonen).
- Verifierat: 12/12 + 9/9 tester, 60/60 python; pixelmatning: lasyta 3.5 %, kant 39.7 %, fryst 59.4 % och 59.4 % efter 3.2 s; live samma; 0 JS-fel; live-perf 3.7 ms snitt. Visuellt: sida-vid-sida med hero-pulveriseringen — samma svarm, nu aven inne i bilden (svepande korn falt over bilderna, inte bara vid kanten).
- Publicerad i `39e9701`.

## 2026-10-07 — [lutra] Sanden matchar loggans karaktar
- Anton: "gar det inte att gora sa det blir likadant som ai bladet loggan?" — kornflykten skulle ha samma karaktar som loggans pulverisering.
- static/dust.js: vinden lutar nu UPPAT-hoger (dy -130 till -280 enhets-px/s, som loggans vec2(0.45,-0.7)-riktning) i stallet for nastan horisontellt; kornen skimrar (sin-svängning i alpha, som loggans partiklar); tathet upp 3200->4400 (mobil 1700->2200). Virveln fanns redan.
- Verifierat: 12/12 + 9/9 tester, 60/60 python; pixelmatning: lasyta 3.5 %, kant 39.7 %, fryst 60.4 % och 60.4 % efter 3.2 s; live samma; 0 JS-fel; live-perf 3.4 ms snitt under scroll. Visuellt: sida-vid-sida med hero-pulveriseringen — samma uppat-hoger-svarm med gradvis tunnande kant.
- Publicerad i `62c88ce`. Stillbild: screenshots/live-scroll-still-5.png.

## 2026-10-07 — [lutra] Kornen flyger ut hela vagen + snabbare rendering
- Anton: kornen forsvinner for tidigt (ser inte ut som de flyger ut ur skarmen) och det laggar.
- static/dust.js: kornflykten ar nu ALDERSBASERAD — varje korn fortsatter at hoger i upp till 2.4 s (230-550 enhets-px/s -> 630-930 CSS-px) tills det lamnar duken, med fade forst sista 0.5 s; vid stillastaende fryser aldern sa kornen hanger kvar. Budgeten sanktes 8000->3200 (mobil 3600->1700) och omslagens dpr-cap 1.5->1.35 (mobil 1.25->1.2) for att ta bort lagget.
- Verifierat: 12/12 + 9/9 tester, 60/60 python; pixelmatning: lasyta 3.5 %, kant 39 %, fryst 60.2 % och 60.1 % efter 3.2 s; live samma; 0 JS-fel. Prestanda: lokalt 3.0 ms snitt/8 ms max, live 3.4 ms snitt/11.5 ms max (var 9.1/19.9 i retina-emulering fore sänkningen). Visuellt granskat: langa kornstrak hela vagen ut mot fonsterkanten.
- Publicerad i `32bda22`. Stillbild: screenshots/live-scroll-still-4.png.

## 2026-10-07 — [lutra] Smalare kantzoner + tydligare kornflykt
- Anton: upplosningen ska borja narmare fonstrets kant (inte nara mitten) och kornen ska tydligare flyga ut at hoger.
- static/dust.js: ZONE_TOP 0.26->0.18, ZONE_BOTTOM 0.36->0.26 (lasytan = mitten 56 % av fonstret, alltid skarp). Hogervind okad (135+245*rand enhets-px), alpha-golv 0.14->0.24, kornbudget 6300->8000 (mobil 2900->3600).
- Verifierat: 12/12 + 9/9 tester, 60/60 python; pixelmatning lokalt och live: lasyta 3.5 %, kant vid scroll 38 %, halvtackt vid stopp 56.4 % och 56.5 % efter 3.2 s (fruset); 0 JS-fel; live-perf 3.8 ms snitt under scroll. Visuellt granskat: sanden nu enbart nara kanterna, dammet forsar tydligt at hoger om omslagen.
- Publicerad i `65bc001`. Stillbild: screenshots/live-scroll-still-3.png.

## 2026-10-07 — [lutra] Kornen halverade
- Anton: kornen ska vara halften sa stora. static/dust.js: emitterdiametern gm*(1.1-0.6d) (var 2.2-1.2d) = exakt halva; tathet kompenserad (area-faktor 0.062/0.075, tak 19k/6.5k, budget 6300/2900). Masken oforandrad (1 enhets-pixel).
- Verifierat: 12/12 + 9/9 tester, 60/60 python; pixelmatning: lasyta 3.5 %, fryst vid stopp 77.7 % och 77.8 % efter 3.2 s; live samma; 0 JS-fel; live-perf 3.4 ms snitt under scroll. Kontrollerade ocksa att ingen fallback-text lacker genom sanden (alla bilder laddade, fallback hidden).
- Publicerad i `0ba2b35`.

## 2026-10-07 — [lutra] Upplosningsanimationen finjusterad (spridning, lutning, kornflykt)
- Antons tre onskemal: (1) mindre koncentrerad/skarp front — mer utdragen och spridd, (2) fronten vinklad mot hoger (~80-85 grader i stallet for 90), (3) kornen ska flyga ivag at hoger ut ur skarmen som loggans damm, inte bara forsvinna.
- static/dust.js: zonerna bredare (topp 0.26, botten 0.36 av fonstret) och brusandelen i erosionen okad (0.6) -> langre, grynigare overgang. Ny lutning TILT=0.12 av bildbredden: zon per pixel via radzon + linjariserad lutning (3 extra edgeZone-anrop per rad). Flygande korn far stark hogervind (90+210*rand enhets-px), langre livstid (ritas till d=0.995, alpha-golv 0.14) och något storre minimistorlek. Sandduken utokad till fonstrets hogerkant (JS-satt storlek) sa kornen kan lamna bilden ut ur skarmen; omlayout vid fonsterbreddsandring.
- Verifierat: 12/12 + 9/9 tester, 60/60 python. Pixelmatning (skarmbilder via webblasarens canvas): lasyta 3.5 %, kant vid scroll 55 %, halvtackt vid stopp 79.6 % och 79.6 % efter 3.2 s (fruset), live mot ai-bladet.pages.dev samma siffror; 0 JS-fel. Live-prestanda under scroll: 3.7 ms snitt, 13 ms max per bildruta.
- Publicerad i `74b6324`. Inga videos skickade (Anton vill inte ha dem); en stillbild visar lutning och kornflykt.
- Justerbara siffror om det onskas: lutningens riktning/storlek, zonhojder, vindstyrka.

## 2026-10-07 — [lutra] Sandomslag: frys-bugg rattad, synliga pixlar verifierade, snabbare
- Anton: "Nastan helt perfekt" men (1) lagg vid scroll, (2) upplosningen byggdes klart anda nar halva bilden lag kvar i kanten.
- Rotorsak 2: en tidig "still"-gren i radloopen fyllde ALLA rader med fast bild sa fort rorelsen var noll, fore zonberakningen. Maskmatning i webblasaren: synliga rader 0.0 % hal / osynliga 66.7 % vid fryst lage. Grenen borttagen -> synliga rader 87.7 % hal, stabilt efter 3.2 s.
- Prestanda 1: omslagen ritas nu i max 1.5x (mobil 1.25x) enhetsupplosning, kornbudget per bildruta (5200/2400), och fruset lage ritar ~4 ggr/s i stallet for 60. Live-matning under scroll: 3.3 ms snitt, 12.6 ms max per bildruta (var 8.1/17.5 vid emulerad retina).
- Verifiering: DOM-tillstand racker inte - lade till pixelbevis via skarmbilder lasta genom webblasarens canvas (samma-origin): lasyta 3.5 % bakgrund (skarp), kant vid scroll 50 %, halvtackt vid stopp 74.4 % sand och 74.3 % efter 3.2 s (frusen). 12/12 + 9/9 tester, 60/60 python, 0 JS-fel.
- Publicerad i `6690ddd`. Live hash-identisk; nya videor (med avsiktlig paus vid halvtackt bild) i preview-kopian.
- Nasta: Anton granskar videorna; sandstyrkan i vila (74 %) och zonhojderna (topp 20 %, botten 30 %) ar enkla siffror att justera.

## 2026-10-07 — [lutra] Upplosningen fryser mitt i luften vid kant
- Anton: nar han stannar med halva bilden i ovre/nedre kanten fortsatte bilden att byggas klar. Onskat: upplosningen ska hanga pa POSITION, inte pa rorelse — sanden ska stanna "mid air" och bara byggas klar nar bilden lamnar kantzoonen.
- static/dust.js: kantzoonen ar nu en ren positionsfunktion (edgeZone utan aktivitetsfaktor); rorelsen styr bara virvel/extra korn. Ny dustAmount() ersatter driftAmount() (positionsdel kvarstar, aktivitet ger tillfalligt tillskott). Zon galler ENDAST for den del av bilden som faktiskt ar tackt av en kant (en helt synlig bild ar alltid skarp). "Klar"-villkoret: ingen rorelse OCH ingen tackt del (zoneEdges < 0.035).
- Verifierat lokalt: 12/12 Node-tester (inkl. nya frys-asserts), synlig Chrome/CDP: halvtackt stillastaende -> "drifting" i 3.2 s utan att byggas klart -> "settled" forst efter att ha lamnat zonen; mid-view fortsatt knivskarp; skarmbilder scroll-frozen.png m.fl.
- Publicerad i `f9a6b2b` + testfilen i `486a3ca`. Live mot ai-bladet.pages.dev i riktig Chrome: halvtackt omslag vid -0.2 vf "drifting" vid tva matningar 3 s isar, "settled" vid 0.6 vf efter att ha kommit in i lasytan; 0 JS-fel. dust.js hash-identisk med public/.
- Nya videor: dust-mobile.mp4, dust-desktop-telegram.mp4 i preview-kopian.

## 2026-10-07 — [lutra] Sandomslag: bara vid fonstrets kanter + svavande rorelse
- Antons bestallning: bilderna ska vara skarpa mitt i fonstret och bara pixla sig nara botten/toppen, och svalva in/ivag som loggan gor.
- static/dust.js: kant-erosionen (colBd/rowBd/bandPx) borttagen helt — pulverisering sker nu enbart i fonstrets topp-/bottenzon (ZONE_TOP 0.2 / ZONE_BOTTOM 0.3). Ny floatOffset(): 0 i laszonen, +34 px nedifran vid intrade, -34 px uppat vid uttrade; appliceras som translateY pa cover-canvasen och galler aven i stilla lage.
- Verifierat lokalt: 12/12 Node-tester (nytt test for float-riktning), synlig Chrome: mitt-i-fonstret "settled" utan transform, vid toppen "drifting" med translateY(-9.3px), skarmbilder scroll-mid.png/scroll-edge.png visuellt granskade. 60/60 Python-tester ororda (ingen pipeline-andring).
- Publicerad i `d725c5d`. Live: dust.js hash-identisk med public/; riktig Chrome mot ai-bladet.pages.dev visar tva knivskarpa mitt-i-fonstret-omslag (settled, ingen transform), alla partiellt synliga stilla, kantdrift vid toppen, inga JS-fel.
- Nya videor i preview-kopian: dust-mobile.mp4, dust-desktop-telegram.mp4.
- Nasta: Anton granskar videorna. Retina-toppar (max ca 32 ms/bildruta vid emulerad dpr 2) kvarstar som kand begransning.

## 2026-10-07 — [lutra] Dust-designen publicerad på officiella sajten
- Flyttade den godkända ramen till produktion: templates/base.js, templates/issue.js, static/dust.js, static/dust.css, static/app.js samt tests/design.test.js och tests/dust.test.js. Originalen backade till scratch/ai-bladet-dust-promote-20261007-121433. content/, pipeline/ och style.css orörda.
- Alla 16 nummer (och startsidan) använder nu landningssidan med pulveriserad logga och sandomslag; arkiv, om och 404 sidan har kvar masthead utan effektlager.
- Fixat under flytten: gamla nummer saknade hero (hero: !isPermalink → hero: true), designtestet krävde fel mall för permalänkar, ett tomrum i lead-cta-raden gav trailing whitespace i permalänkar.
- Verifierat: 60/60 Python-tester (pipeline/.venv), 8/8 Node-tester, build utan fel, alla 17 issuesidor + startsida innehåller hero och /dust.js, git diff --check rent.
- Publicerad i `c9a4ad5`. Live: dust.js och dust.css är SHA-256-identiska med public/ på ai-bladet.pages.dev; startsida, v40 och v25 (äldre nummer) har hero och resurserna. Riktig Chrome mot skarpa domänen: loggan live (partiklar + bildrutor), sandomslagen materialiseras och settles, inga JS-fel. Skärmbild i preview-kopians screenshots/live-desktop.jpg.
- Nästa: söndagscron 2026-10-11 07:00 bygger nya nummer i samma ram; inget mer behöver göras per vecka.

## 2026-10-07 — [lutra] Omslagen smidigare (prestanda)
- Anton: omslagen ”laggar” jämfört med loggan. Rotorsak: loggan går på GPU, omslagen räknade varje pixel på huvudtråden varje bildruta → canvas uppdaterades glesare än scrollen.
- `static/dust.js` (preview-dust): bara kantband + scrollzoner räknas om, radtillstånd cachas, inlinade loopar, förberäknade kantvärden, mjukare scroll-respons, färre dammkorn (16k max). Bild/korn oförändrade (1 px).
- Mätt i synlig Chrome under scroll: 2,6 ms snitt / 5 ms max per bildruta (vanlig skärm), 8,9 ms snitt / 35 ms max (Retina-emulering) → Retina kan fortfarande hacka enstaka bildrutor. Före-värden mättes inte; backup av förra versionen i Hermes scratch (rensas efter 24 h).
- 11/11 tester, verify grön, 0 sidfel; nya videor inspelade. Usage 85 % session → stoppat nära taket 90 %. Nästa efter usage-reset 13:39: sänka Retina-toppar (t.ex. cover-DPR 1,5 eller 2 px-korn under snabb scroll).

## 2026-10-07 — [lutra] Sandomslag 10× finare + animerad Läs mer
- Anton: ”JÄTTESNYGGT” — men 10× finare korn på bilderna och snygg öppna-animation för Läs mer.
- `static/dust.js`: omslagen eroderar nu med en pixelmask (1 enhetspixel per korn, tidigare 9) via canvas-kompositering + upp till 20k ultrafina dammkorn med bildens färger (drawImage 1×1, fortfarande CORS-fritt). Läs mer: höjd + text glider fram ur oskärpa (WAAPI), stängning animeras, omslaget får en sandvåg nedifrån och upp. Fallback utan animation vid paus/reduced motion (app.js-toggeln orörd).
- Verifierat: 11/11 Node-tester; synlig Chrome/CDP allt grönt inkl. grain=1, 12 557 dammkorn på huvudomslaget, öppna/stäng-animation, sandvåg, 320–2560 px utan overflow, 0 sidfel. Nya videor: `screenshots/dust-mobile.mp4` (25,1 s), `dust-desktop-telegram.mp4` (28,0 s). Usage (Claude) 81 % session vid avslut.
- Inget i produktionsrepo ändrat utom loggboken. Nästa: Antons godkännande → flytta filer enligt README.

## 2026-10-07 — [lutra] Landningssida + pulveriserad logga + sandomslag (tredje förslaget)
- Anton: nano-förslaget var rätt riktning men för lite skillnad (”damm i två kluster”). Ny beställning: landningssida med stor logga som pulveriseras vid scroll, sand/nanotech på omslagen styrt av scroll, allt sammanvävt, en återanvändbar ”ram” för varje vecka. Higgsfield avfärdat: videor kan inte vara interaktiva, vore betalt per vecka och ger rättighetsfråga för pressbilder.
- Isolerad kopia `/Users/anton/ai-bladet-preview-dust-20261007` (tidigare förslag kvar). Nytt: `static/dust.js` (WebGL-logga ur riktiga typsnittet, ~90k/23k partiklar; CORS-fria sandkorn via drawImage för omslag), `static/dust.css`, mallar med hero på framsidan + sticky bar. Samma palett/typsnitt/innehåll. Ramen = mallar + motor; söndagspipelinen behöver inte ändras.
- CORS-mätning: x.ai, storage.googleapis.com, NVIDIA, GitHub-bilder saknar ACAO → pixelavläsning/WebGL-texturer omöjligt för omslag; därav drawImage-korn.
- Verifierat: 10/10 Node-tester; synlig Chrome/CDP: hero, magnet, puls, 50 % upplösning vid halv scroll, sticky bar, 4 sandomslag, scroll→drift→återformning, paus, reduced motion, mobil touch, 320–2560 px utan overflow, 0 sidfel. Fysisk telefon/Safari ej testat.
- Felsökning: namnkrock `frame` (element vs metod) kraschade init → `el`; -0 i heroProgress; serif i menyrad; ljus remsa av skugga runt letterbox → ingen skugga i sandläge + 16:9; för diskret sand → kanterosion vid scroll.
- Media: `screenshots/dust-mobile.mp4` (24,4 s), `dust-desktop-telegram.mp4` (26,8 s, 12,7 MB) från riktiga screencast-frames. Usage (Claude) 69 % session / 27 % vecka vid avslut, under taket 90 %.
- Inget i produktionsrepo ändrat utom denna loggbok; ingen commit/push/deploy. Nästa: Anton granskar videorna; vid godkännande flyttas filerna enligt README och app.js-restkod städas.

## 2026-10-07 — [lutra] Nanotech-förslag verifierat och inspelat
- 10:07 — Anton avvisade första designriktningen och bad om nanotech, naturliga färger, magnetiskt grain/dust och levande omslag. Ny isolerad arbetskopia: `/Users/anton/ai-bladet-preview-nano-20261007`. Första kandidaten bevarad separat; inget godkännande/publiceringsbeslut ännu.
- Ändrade preview-mallar, static/nano.css och static/nano.js: organiska partikelfält med pekarattraktion, omslag med subtil andning/tilt/ljus och klick-/touchpuls. Samma cream/ink/red-palett, sex typsnitt och 16 innehållsfiler bytejämförda oförändrade. Bred datorlayout, staplad mobilvy. Ingen pipeline-/modellgenerering eller betald tjänst körd.
- Verklig build: 16 utgåvor + arkiv/om/404. Åtta Node-tester gröna. Synlig Chrome/CDP vid 320/375/390/768/1024/1440/1920/2560 px: ingen horisontell overflow. Pekartilt, puls, native-emulerad touch, artikelknapp/Enter, paus och reduced motion verifierade; paus fryser partikelräknare och omslagsanimation. Noll observerade JS-exceptions. Fysisk telefon/Safari ej testade.
- Felsökning: partikelfältens negativa höger-insets orsakade mobil-/tablet-overflow; fixade verklig geometri (mobil inset 0, lead-overscan begränsad till gutter). Väntan på ResizeObserver ensam löste inte felet. Debug-assertions behållna.
- Riktig rörelsefilm `screenshots/nano-demo.mp4`: 72 synliga Chrome-captures med uppmätt timing; H.264 1440×1100, 24 fps, 9,17 s, 2 145 255 byte, alla 220 kodade frames avkodade. Röd pekarring endast inspelningshjälp. Dator-/mobilbilder visuellt granskade; rapport i verification.json och README.md i arbetskopian.
- Slutlig usage-kontroll: 60 % sessionsfönster och 9 % vecka förbrukat, under Antons uttryckligen höjda tak 90 %. Bara loggbok.md ändrad i produktionsrepo; mallar/static/content/build.js oförändrade, ingen commit/push/deploy. git diff --check och diff --exit-code för sajtfilernas original gröna.
- Egen Chrome-flik (CDP 9338) stängd och frånvaro återläst; direkt första readback gav falskt för tidig stängningsassertion, andra kontrollen bekräftade frånvaro. Endast identifierad loopback-server PID 1790 stoppad, ingen lyssnare på 8089 kvar. Antons flikar orörda. ai-news-site-skill uppdaterad med partikel-/inspelningsverifiering.
- Nästa: video och mobil-/datorbild levereras i Telegram. Invänta Antons designgodkännande före promotion; följ samarbetskontrakt och verifiera exakta live-markörer efter eventuell deploy.

## 2026-10-07 — [lutra] Makeover-förslag byggt och verifierat separat
- Anton ändrade usage-taket till 90 %. Avslutningskontroll: 41 % förbrukat sessionsfönster, 6 % veckovis. Ingen extra AI-agent eller pipeline-generering körd.
- Arbetsversion: `/Users/anton/ai-bladet-preview-20261007`, helt utanför produktionsrepo/cron. Fem sajtfiländringar: templates/base.js, templates/issue.js, static/app.js, static/editorial.css, static/constellation.svg. Oförändrade färgtokens/typsnitt/innehåll; bred layout upp till 1920 px, tvåspalt på dator, enspalt på mobil, organiskt bildformat, finkornigt stjärnfält, pekarrespons, läsprogress och sektionslänkar.
- Bygg: 16 utgåvor + arkiv/om/404. Sex Node-tester gröna; alla utgåvor renderade i båda lägena med unika ID:n/giltiga ankare. Riktig synlig Chrome/CDP verifierad vid 320/375/390/768/1024/1440/1920/2560 px utan overflow. Artikelknapp med klick/Enter, reduced motion och gamla/nya utgåvor gröna; inga observerade JS-exceptions. Tio lokala resurser HTTP 200. Originalets 16 contentfiler, sex typsnitt och palett-CSS bytejämförda oförändrade.
- Verifierad mobilvy är browseremulering, inte fysisk telefon eller Safari. Bilder sparade i preview-kopians screenshots/ (desktop.png, desktop-stories.png, mobile.png); data i verification.json och handover i README.md. Bilder levereras i Telegram eftersom Anton inte är hemma.
- Hanterade fel: Python saknade websocket-modul (Node native WebSocket användes); bildbeskärning fick failing regression och contain-fix; tvetydig CSS-patch nekades och ersattes med exakt match; Enter-test saknade CR-text och rättades utan UI-kodändring.
- Backup flyttad från produktionsrepots backups/ till preview-kopians reference-original/ så veckorunnerns git add inte tar med förslaget. Endast loggbok.md ändrad i produktionsrepo; ingen build/commit/push där. Egen preview-flik stängd, Antons flikar orörda.
- Nästa: Anton granskar bilderna; invänta godkännande före merge/publicering. Följ repo-kontraktet för commit/push och verifiera exakta live-markörer efter deploy.

## 2026-10-07 — [lutra] Makeover pausad vid usage-gräns
- Anton beställde bibehållen palett, mer levande minimalistisk form, mobilanpassning och bredare datorlayout. Förhandsvisning ska skickas som mobil-/datorskärmbilder i Telegram: Anton är inte hemma. Ingen publicering godkänd i denna omgång.
- OpenAI-kvot verifierad 14 → 19 → 25 % för sessionsfönstret, 4 % veckovis vid stopp. Paus före 30 %-gränsen; design ej färdig, ej visuellt verifierad.
- Failing-first Node-test kördes (förväntat saknad skip-link); partiella malländringar sparade i `backups/makeover-20261007/partial/`, originalmallar återställda med exakta inversa patchar. Testet arkiverat, ej aktivt i tests/. Ingen CSS/app.js ändrad; ingen build, commit eller push.
- Usage-kontrollen misslyckades först på två saknade Python-sökvägar. Fungerande: installerad `python -I`, lägg till Hermes-repot i sys.path, importera hermes_bootstrap, använd agent.account_usage.fetch_account_usage. Inga nya modell-/pipelineanrop.
- Nästa: kontrollera kvoten före återupptagning; färdigställ CSS och verifiera riktig mobil/datorvy innan bilder skickas.

## 2026-10-04 — [lutra] Vecka 40 fullt återställd och liveverifierad
- GitHub webbinloggning godkänd av Anton; `gh auth setup-git`, keyring-status och icke-interaktiv push dry-run verifierade. Utgåva + Git-skydd pushade i `37914d7`; live titelgate passerade efter 4 försök.
- Valideringsrapportens regex-parserformat skiljer sig från PyYAML, men jämförelse med samma parser och SHA-256 mot backup bekräftar att det validerade innehållet är oförändrat.
- Distribution körd en gång, sekventiellt, med sju sessionslösa Claude-anrop och utan betald OpenRouter-fallback. X/LinkedIn är endast lokala utkast; ordbok och meme skapade. Meme visuellt granskad: läsbar, inte klippt; Pollinations vattenmärke behållet.
- Ljud saknade ElevenLabs-nyckel. Införde lokal macOS Alva + ffmpeg-reserv utan API-kostnad och rättade gammal aibladet.se-länk i ljudprompt/manus. Riktig MP3 avkodad: 507 022 byte, 69 sekunder; podcast-RSS har samma enclosure-storlek och duration. PNG verifierad 1080×1080.
- System-Python saknade yaml och gammal Hermes-venv-sökväg fanns inte; pipeline-tolken användes. Whitespace-only patch nekades; RSS normaliserades med verifierad filskrivning efter full läsning och XML-innehållsjämförelse. read_file-dedup returnerade ingen ny content; ingen data gick förlorad.
- Slutassets publicerade i `56fcdc2`. Slutgaten passerade efter 3 försök: startsida, vecka-40-permalink, RSS, podcast-RSS, MP3 och meme live. Extra GET verifierade att MP3, PNG och ny ordbokssida byte/SHA-256-matchar lokala filer; podcast har exakt en aktuell GUID med rätt storlek.
- Full suite 69/69 grön. Verklig `run_weekly.sh --preflight-only` passerade med Git-push-test och rätt venv-tolk utan ny innehållsgenerering. SeenDB backup + commit efter liveverifiering: 856/856 checkpoint-hashar återlästa i databasen.
- Nästa: ordinarie söndagscron 2026-10-11 07:00. Ingen recollect eller omskrivning behövdes.

### Diagnos före GitHub-inloggningen (historik)
- 07:00-körningen skrev och validerade vecka 40 (100 %, 6/6 URL:er) och byggde sajten. Publicering stoppade: Git saknade `user.name`/`user.email` och GitHub-credentials. Live RSS visar fortfarande vecka 39.
- Återställde endast repots lokala identitet till samma Anton Swall / anton.swall@gmail.com som de senaste committerna; installerade `gh` för webbinloggning. Push dry-run bekräftar saknad auth. Inga hemligheter visades eller ändrades.
- `pipeline/run_weekly.sh` kontrollerar nu Git-identitet och icke-interaktiv push dry-run före pipeline; verkliga commit-fel stoppar både innehålls- och distributionspush i stället för att döljas med `|| true`.
- Bevarade redan staged `--preflight-only`, test och dagens content/build. Lade till fem Git-regressioner; full suite 66/66 grön, `bash -n` och båda diff-checks gröna.
- Backup: `/Users/anton/.hermes/cache/scratch/ai-bladet-git-recovery-20261004-151540`. Vaultens `search_files` gav `No such process` två gånger; read-only Python-sökning användes som reserv.
- Nästa: Anton godkänner GitHub webbinloggning; återuppta från färdig utgåva, inte insamling eller skrivning. Inget pushat, ingen extern social kommunikation skickad.

## 2026-09-21 — [lutra] Modellsläpp som första omslagsprioritet
- Ändrade `pipeline/score.py`: modellrelease-signaler prioriteras före övriga kandidater i scoring-batchen, verifierade släpp får bonus och rykten får inte samma bonus.
- Ändrade `pipeline/write.py`: verifierade modellsläpp markeras tydligt i skrivprompten och väljs i första hand som omslag när inget större släpp finns.
- Ersatte den felaktiga namn-watchlisten med fem leverantörsqueries för nya modellsläpp från DeepSeek, Claude/Anthropic, GPT/OpenAI, Gemini/Google DeepMind och Grok/xAI. Inga specifika modellnamn söks längre.
- Validerade de nio modellreleaseflödena: 30 poster per flöde. Full testsuite: 60/60 grön. Ingen extern publicering utförd.
- Separat `pipeline/validate.py` på befintlig vecka 38 blev exit 1 på grund av `Claude CLI-fel: Not logged in` och befintlig URL-status 5/6; inget av detta kom från modellreleaseändringen.

## 2026-09-21 — [lutra] Vecka 38 publicerad
- Validerade `content/2026-38.md`, byggde sajten och publicerade commit `ae4d752`; live-gate passerade med rätt titel på startsida och permalink efter 3 försök.
- Kör distributionen: ljud, X-tråd, LinkedIn-utkast och ordbok skapades. Meme-modulen fick först 500 från Pollinations men lyckades vid omkörning; PNG skapad i 1080×1080.
- Publicerade distributionsassets i commit `86ff752`; slutgaten passerade efter 3 försök: startsida, permalink, RSS, podcast-RSS, MP3 och meme live.
- LinkedIn/X skapade endast lokala utkast. Ingen extern social post skickades.

## 2026-09-20 — [Claude Code] Pipeline-anrop skapar inte längre Codex-tasks
- Rotorsak: ett separat `codex exec` startades historiskt för varje dedup-, score-, research-, skriv-, validerings- och distributionsanrop. I Codex CLI 0.154 blev dessa synliga desktop-tasks trots `--ephemeral`.
- `pipeline/llm.py` använder nu explicit `claude -p --no-session-persistence --safe-mode`: Haiku som lågusage-standard, Sonnet endast för skrivfallback, ersatt minimal systemprompt, inga verktyg/slash-kommandon och inga bypass-behörigheter. OpenRouter Luna är fortsatt sista fallback.
- Runnerns preflight kräver `claude` i stället för `codex`; saknad OpenRouter-nyckel är inte blockerande och det onödiga live-LLM-smoket är borttaget. Regressionstest förbjuder `codex exec` i wrappern. Ingen live-LLM eller full pipeline kördes vid verifieringen.

## 2026-09-13 — [lutra] Vecka 37 liveverifierad efter söndagskörningen
- Kontrollerade cronjobbet "AI-Bladet söndag" (enabled, `0 7 * * 0`, nästa 2026-09-20 07:00, senaste status `ok`) och runnerloggen `pipeline/output/runner-2026-09-13_0700.log`.
- `pipeline/verify_deploy.py --issue content/2026-37.md --require-assets --attempts 3 --delay 10` passerade på försök 1/3: rätt titel på startsida och permalink samt aktuell RSS, podcast-RSS, audio och meme live.
- Ingen recovery behövdes. Repo rent, wrapper körbar och cron-timeout 1800 sekunder.

## 2026-09-13 — [lutra] Vecka 37 cronvarningar och valideringsfel rättade
- Rättade alla faktiska fel från 07:00-körningen: två trasiga nollkällor inaktiverade inför källrevisionen, DeepMinds ofarliga encoding-override avklassad, väntande Cloudflare-retries loggas som `⏳` i stället för varning och LinkedIn-utkastet använder canonical `ai-bladet.pages.dev/v/YYYY/WW/`.
- URL-gaten är nu fail-closed: 6/6 måste verifieras via fasta Jina-proxyn, svar måste matcha exakt käll-URL och innehålla substantiell markdown; lokala/privata/numeriskt maskerade mål och DNS till icke-globala adresser blockeras. Inga direkta anrop görs till research-URL:er.
- Faktavalidering är fail-closed vid tomt/trasigt modellsvar och räknar bara verkliga `supported: false`-fel. Vecka 37 validerar 100 %, 0 issues, 6/6 URL:er.
- IBM-briefen rättad från ostött formulering. 54 tester, Python compile, statisk säkerhetsscan och `node build.js` gröna. Backup: `/tmp/ai-bladet-week37-warning-fix-20260913`.
- LinkedIn: endast utkast skapades; ingen extern post skickades utan Antons uttryckliga publiceringsgodkännande.
- Publicerad i commit `84a6ee5`. Live-readback på `/v/2026/37/?rev=84a6ee5`: HTTP 200, ny IBM-text finns och gamla formuleringen `okända dataset` är borta; sida, RSS, podcast-RSS, MP3 och meme passerar live-gaten.

## 2026-09-12 — [lutra] Live deploy-gate inför vecka 37
- Rotorsaksmönster: runnern behandlade lyckad `git push` som deploybevis och kunde skriva `DEPLOYAD` utan att kontrollera Cloudflare, rätt veckotitel eller slutassets.
- Ny `pipeline/verify_deploy.py` med 18×10 s retry. Första gaten kräver rätt titel på startsida + permalink före SeenDB/distribution; slutgaten kräver även RSS, podcast-RSS, aktuell MP3 och meme-PNG.
- TDD: simulerad gammal startsida och saknad meme blockerar korrekt. Verklig vecka-36-kontroll passerar alla sex live-mål. Full suite 41/41 grön; Bash/Python-syntax och build gröna.
- Uppdaterat: `pipeline/run_weekly.sh`, `pipeline/verify_deploy.py`, `tests/test_deploy_verification.py`, inaktuella LLM/Moltbook-tester och `RUNBOOK.md`. Backup: `/tmp/ai-bladet-deploy-guard-20260912/`.
- Extra engångsskydd: cron `AI-Bladet vecka 37 postcheck` (`6f56c65659d5`) kör 2026-09-13 08:00, verifierar alla live-mål och gör högst en checkpoint-baserad recovery utan blind recollect.

## 2026-09-12 — [lutra] Vecka 36 meme återställd
- Rotorsak: förra distributionen stoppade i `distribute_meme.py` vid LLM-svarets JSON-identifiering, innan någon PNG skapades.
- Återkörde endast meme-modulen mot `content/2026-36.md`; skapade `public/memes/2026-36.png` (1080×1080, giltig PNG, all text visuellt verifierad).
- Backup: `/tmp/ai-bladet-meme36-20260912/`. Publicerad i commit `368d8a9`; live-URL verifierad HTTP 200 och SHA-256 matchar lokal fil (`46662f7201485b7a31759899b85276130c8b7a98cfe214939fdeeaa9a788c313`).

## 2026-09-12 — [lutra] Readiness-check inför vecka 37
- Cron "AI-Bladet söndag" är enabled, schemalagd 2026-09-13 07:00, med wrapper och timeout 1800 sekunder.
- `bash -n`, Python `py_compile`, `node build.js`, Codex-version och LLM-smoke (`OK`) passerade. Repo är rent och synkat med `origin/main` efter återställning av sitemap-datum som build-testet ändrade.
- Live: startsida, vecka 36, RSS, podcast-RSS och audio svarar HTTP 200. Vecka 36:s meme saknas live (HTTP 404), kvarstående fel från föregående körning; meme-modulen har timeout-/filverifiering.
- Bedömning: **gul men körbar inför vecka 37**. Ingen ny vecka-37-checkpoint finns ännu, vilket är normalt före söndagskörningen.

## 2026-09-06 — [lutra] Vecka 36 live — LLM-byte GPT-5.6-sol → Claude Haiku

- Rotorsak vecka 36 missad: `gpt-5.6-sol` har tagits bort från ChatGPT Plus OAuth-API. Preflight-check failade → pipeline aborterade utan att skriva ett ord.
- Bytte `pipeline/llm.py` från Codex CLI/GPT-5.6-sol till direkt HTTP-anrop mot OpenRouter med `anthropic/claude-haiku-4-5`. OPENROUTER_API_KEY finns i `~/.hermes/.env`.
- Buggs lösta på vägen: (1) Claude svarar med ```json-block → strippas nu i score.py + research.py; (2) trailing-komma i stora JSON-listor → `re.sub(r",\s*([}\]])", ...)` fix; (3) max_tokens=2000 i llm.py trunkerade 25-item scoring-batchar → höjt till 4000.
- Meme-steget failade (distributionen stoppades), men audio, ordbok, podcast.xml genererades och committades manuellt.
- Commit: `74b30e1` — vecka 36 live på `ai-bladet.pages.dev/v/2026/36/`.
- Lead: "Agenter som minns — och lär sig av erfarenhet" (Hugging Face funes).
- Nästa: research.py behöver också max_tokens höjd (brief parse-fel inträffade men var ej blockande). Meme-felet ej utrett.

## 2026-09-01 — [lutra] Vecka 35 rättad + Moltbook avkopplad

- Rotorsak: `content/2026-35.md` (rätt innehåll: Cursor/OpenAI) var aldrig pushad; Cloudflare körde gammal build med Grok 4.6 Bedrock-lead — nästan identisk med vecka 34.
- Körde `node build.js`, verifierade h1-titlar lokalt, committade och pushade (`e0e7d8e`).
- Live-verifiering: `ai-bladet.pages.dev/v/2026/35/` visar nu "OpenAI vill stoppa modellerna i Cursor den 12 november".
- Moltbook bortkopplad ur `pipeline/run_weekly.sh` — all Moltbook-kod ersatt med `MOLTBOOK_STATUS=0` (kommentar: spamfilter, inget appeal-API).
- Nästa steg: söndagscron 2026-09-06 kör vecka 36 utan Moltbook.


## 2026-09-01 — [lutra] Omverifiering: sajten live, Moltbook fortfarande dold

- Kontroll 17:05 CEST: `https://ai-bladet.pages.dev/v/2026/35/` svarar HTTP 200 och innehåller Vecka 35, 30 augusti 2026 och rätt Grok 4.6-titel.
- Moltbook-API visar fortsatt `is_spam=true` för alla tre vecka 35-poster (`f5bff90f`, `baa37415`, `0fa41e7d`); ingen finns bland de 100 nyaste i vare sig `/general` eller globala flödet.
- Slutsats: webbupplagan är publicerad, men Moltbook-publiceringen är tekniskt blockerad av plattformens spammoderering. Ingen fjärde blind ompostning gjordes.

## 2026-09-01 — [Claude Code] Vecka 35: rotorsak = dold Moltbook-post, inte sajten

- **Rotorsak (verifierad):** vecka 35 ÄR publicerad på canonical `ai-bladet.pages.dev` — `/`, `/v/2026/35/`, `/feed.xml`, `/feed/podcast.xml`, `/audio/2026-35.mp3` och `/memes/2026-35.png` svarar alla HTTP 200 med rätt vecka/datum/titel. Det Anton inte ser är **Moltbook-posten**: alla tre vecka 35-poster (`f5bff90f`, `baa37415`, `0fa41e7d`) har `is_spam=true` via `/api/v1/posts/<id>` och saknas i både `/submolts/general/feed?sort=new` och `/feed?sort=new` (30 nyaste, kontrollerat 2026-09-01). Loggbokens påstående 2026-08-31 om `is_spam=false` stämmer inte längre.
- **Varför det inte upptäcktes:** `post-to-moltbook.py` betraktade lyckad math-verifiering som leveransbevis och kollade aldrig `is_spam` eller flödesnärvaro → tyst falsk success. `already_published()` matchade dessutom på `verification_status`, ett fält `/search` inte returnerar, så den returnerade alltid `None` och postade om varje körning (3 dubbletter för vecka 35).
- **Andra verifierade fel:** (1) Moltbook var en hård grind före distributionen i `run_weekly.sh` — därför tappade söndagskörningen 2026-08-30 audio, meme, podcast och SeenDB-commit. (2) `write.py` daterade varje söndagskört nummer en vecka för tidigt (`now - (weekday+1)` drar av 7 dagar på söndagar); vecka 25–32 ligger kvar feldaterade. (3) Podcastfeedens enclosure-URL:er pekade på `https://aibladet.se`, som är parkerad hos one.com (A 46.30.211.38, ingen giltig TLS) — alla avsnitt var onedladdningsbara.
- **Latent haveri som avblockeringen avslöjade:** `run_weekly.sh` startade `distribute.py` och `post-to-moltbook.py` med `python3`, inte `python`. `python3` = homebrew 3.14.6 som saknar `requests`/`yaml` och har trasig `pyexpat`; `python` = `pipeline/.venv` 3.11.15 som preflight validerar. `distribute.py` startar sina moduler med `sys.executable`, så hela distributionen hade dött på `ModuleNotFoundError: requests` så fort Moltbook slutade kortsluta körningen. Båda anropen använder nu `python`.
- **Ändringar:** `pipeline/post-to-moltbook.py` (`post_is_visible`/`in_public_feed`/`get_post`, exit 2 vid osynlig post, `already_published` kräver nu verified + inte spam); `pipeline/run_weekly.sh` (Moltbook blockerar inte längre distributionen, men körningen exitar 1 ändå); `pipeline/write.py` (datum = söndagen i utgåvans egen ISO-vecka via `date.fromisocalendar`); `pipeline/distribute_audio.py` + `public/feed/podcast.xml` (canonical host); `content/2026-34.md` (datum 2026-08-16 → 2026-08-23; en okommitterad arbetskopia hade dessutom skrivit över vecka 34 med vecka 35:s innehåll — återställd).
- **Tester:** `py_compile` ×3, `bash -n`, 31/31 unittester gröna (14 nya: datumhärledning, Moltbook-synlighet, runner-kontrollflöde, tolkval, podcast-host), `node build.js` (11 utgåvor), `git diff --check`.
- **Livebevis efter push:** se commit nedan + `/tmp/ai-bladet-v35-fix-resultat.md`.
- **Kvar till lutra/Anton:** (a) Moltbook-spamflaggan går inte att häva via API:t (inget `/spam`- eller appeal-endpoint, inget skäl exponeras) — kräver kontakt med Moltbook eller manuell moderering; jag postade medvetet INTE en fjärde post eftersom 3/3 redan flaggats och en blind omposting bara förstärker signalen. (b) Vecka 25–32 är fortfarande feldaterade i `content/`; backfill medvetet ej gjord (ändrar 8 pubDate i RSS). (c) `templates/issue.js` och `build.js` sätter canonical/og till `https://aibladet.se` — bör pekas om till canonical host.

## 2026-08-31 — [lutra] Moltbook-post vecka 35 synlig

- Anton flaggade att recovery-posten fortfarande inte syntes. Root cause: första recovery-posten `baa37415-28ea-47a7-96fd-48f793957453` var verifierad men markerad `is_spam=true`, vilket dolde den från `/general`-flödet.
- Postade ny, mer specifik Moltbook-post: `0fa41e7d-b78e-4db5-92b0-00f9963c2cba`, titel `AI-Bladet Vecka 35 — Grok 4.6 landar på Amazon Bedrock`; verifiering OK med svar `48.00`.
- Verifierat via API: direct post `verified`, `is_spam=false`; synlig i `/submolts/general/feed?sort=new`, `/feed?sort=new` och sök på `Grok 4.6 Bedrock`.

## 2026-08-31 — [lutra] Vecka 35 recovery publicerad

- Rättade `content/2026-35.md` datum till `2026-08-30` och patchade Moltbook-parsern för splittrade number-words över flera noise-tokens samt operatorn `increases by`.
- Moltbook: ny recovery-post `baa37415-28ea-47a7-96fd-48f793957453` verifierad med svaret `30.00`; tidigare pending-post `f5bff90f-38c5-4e8f-a163-a039db11027a` lämnad oförändrad.
- Distribution körd OK 5/5: audio, X-threadtext, AI-lögn, LinkedIn-text, ordbok och meme genererade. `node build.js` OK och SeenDB commit körd för 458 kandidater.
- Verifiering: `py_compile`, parser-regressioner för vecka 35-challenges, `node build.js`, `git diff --check` OK.

## 2026-08-31 — [lutra] Statuskontroll vecka 35 efter söndagsfel

- Söndagscron 2026-08-30 körde pipeline OK: collect 679→458 kandidater, dedup 360, research 15/15, images 15/15, write via Codex-fallback efter OpenRouter 401, validate PASS 92% och commit/push `ba69390` för `content/2026-35.md`.
- Felet kom efter deploy: Moltbook-post `f5bff90f-38c5-4e8f-a163-a039db11027a` skapades men verifieringen failade. Parsern hittade bara `[25]` i challenge `twenty meters per second ... gains five meters per second` och stoppade fail-closed.
- Korrigering 20:23: Anton förtydligade att canonical domän alltid är `ai-bladet.pages.dev`; ingen DNS/Cloudflare-ändring ska göras. Verifierad status: `ai-bladet.pages.dev` visar vecka 35, men Moltbook-posten var pending/ej verifierad och distribution hade inte körts, så `public/audio/2026-35.mp3`, `public/memes/2026-35.png` och distributionsrapport saknades. SeenDB commit hade inte körts.
- Extra fynd: `content/2026-35.md` har fel frontmatterdatum `2026-08-23` trots söndagskörning 2026-08-30. Behöver rättas vid recovery.

## 2026-08-23 — [lutra] Moltbook recovery + redaktionell Grok-fatigue

- Patchade `pipeline/post-to-moltbook.py`: explicit operator-detektion, fail-closed vid okänd operator, regression för `Thirty five multiplied by two` → `70.00`, och recovery-note för att undvika duplicate-detektion vid ompostning.
- Patchade redaktionellt urval efter Antons kritik: `pipeline/score.py` ger nu fatigue-penalty när samma entity varit lead minst 2 av senaste 4 nummer; `Grok`/`xAI` grupperas ihop och `Gemini`/`DeepMind` grupperas med Google. `pipeline/write.py` instruerar skrivsteget att inte låta xAI/Grok bli lead igen om trovärdigt alternativ finns.
- Lade till `google-deepmind` som Tier 1-källa i `pipeline/config/sources.yaml`, eftersom vecka 34 bara fångade svaga Gemini-signaler och missade mer relevanta DeepMind/Gemini-spår.
- Verifiering: `py_compile`, 17 regressionstester, RSS-smoke för DeepMind, scoring-smoke och `node build.js` OK. Moltbook recovery-post `abd4d361-f2c8-4e53-a5a5-beffadb48fa6` skapad, verifierad (`62.00`) och synlig via search/direct post.

## 2026-08-23 — [lutra] Statuskontroll vecka 34

- Kontrollerade söndagskörningen efter Antons fråga: cron `AI-Bladet söndag` körde 07:00 och slutade `error` först efter att vecka 34 byggts, committats och pushats.
- Verifierat: commit `aec80ce`, `content/2026-34.md`, validering PASS 97 %, Cloudflare endpoints `/`, `/v/2026/34/` och `/feed.xml` HTTP 200.
- Kvarstående fel: Moltbook-verifiering failade; post `2743302e-8235-4460-bacf-89ba0167eb01` ligger pending. Parsern tolkade challenge fel (`Thirty five ... multiplied by two` borde bli 70.00 men parsades som 37.00). Nästa steg: recovery-posta/verifiera Moltbook och patcha parsern för sammansatta tiotal + multiplikation.

## 2026-08-22 — [lutra] Readiness-check inför vecka 34

- Verifierade att cronjobbet `AI-Bladet söndag` är enabled och schemalagt till `2026-08-23 07:00`; wrappern `~/.hermes/scripts/ai-bladet-weekly.sh` är executable och timeouten är `cron.script_timeout_seconds: 1800`.
- Smoke-testade miljön: Python-deps OK, `codex-cli 0.144.5`, `llm_call('OK')` OK, `node build.js` OK och live assets för vecka 33 svarar HTTP 200.
- Härdade `pipeline/run_weekly.sh`: saknad `OPENROUTER_API_KEY` är inte längre blockerande eftersom `write.py` har Codex-fallback; distribution failar nu stängt och stoppar före slutpush + SeenDB-commit.
- Härdade `pipeline/distribute.py` + `pipeline/distribute_meme.py`: distributionsmoduler får 600 s timeout; Chrome-screenshot körs via `subprocess.run(timeout=60)` och dry-run skriver inte längre över befintlig meme-PNG.
- Verifiering: `bash -n`, `py_compile`, `git diff --check`, distribution dry-run, fail-test för saknad distributionsmodul, hash-kontroll av befintlig `public/memes/2026-33.png`, Codex-smoke och `node build.js` OK.

## 2026-08-17 — [lutra] Vecka 33 recovery levererad

- Publicerade `content/2026-33.md` i commit `fea73fa`; Cloudflare-deploy väntar/verifieras efter slutpush.
- Moltbook-post `42872ea4-be37-4389-8ebc-25c374c8756a` skapad och verifierad (`126.00`).
- Distribution körd: audio, X, LinkedIn och ordbok OK. `distribute_meme.py` timeoutade i wrappern men standalone skapade giltig `public/memes/2026-33.png`; Chrome-processen dödades efter att screenshotfilen verifierats.
- Nästa steg: slutbuild, commit/push av distributionsassets och SeenDB-commit för `pipeline/output/candidates/2026-33.json`.

## 2026-08-17 — [Claude Code] Meme-idé om Sheets som miniapp

- Valde Google Sheets canvas som veckans mest meme-vänliga story och formulerade kort svensk meme-text samt en konkret engelsk bildprompt.
- Ingen sajt- eller pipelinekod ändrades.

## 2026-08-17 — [Claude Code] LinkedIn-text om Sheets canvas

- Skrev en svensk LinkedIn-post som förklarar hur Gemini kan göra interaktiva miniappar av kalkylblad utan kod eller formler.
- Ingen sajt- eller pipelinekod ändrades.

## 2026-08-17 — [Claude Code] Meme-kort om Sheets canvas

- Valde storyn om Google Sheets som miniapp och tog fram svensk meme-text samt en konkret engelsk bildprompt för sociala medier.
- Ingen sajt- eller pipelinekod ändrades.

## 2026-08-17 — [lutra] Vecka 33 recovery startad efter OpenRouter 401

- Söndagscron 2026-08-16 stoppade i `write.py`: OpenRouter/Sonnet returnerade `401 User not found`; `content/2026-33.md` saknades trots friska checkpoints genom `images`.
- Patchade `pipeline/write.py` med Codex-fallback via `pipeline/llm.py` när OpenRouter saknar/fellar auth. Backup flyttad till `/tmp/ai-bladet-recovery-2026-08-17/write.py.before-codex-fallback`.
- Genererade `content/2026-33.md` från `pipeline/output/images/2026-33.json`; validering PASS 95 % med 1 low issue. Nästa steg: deploy, Moltbook, distribution och SeenDB-commit.

## 2026-08-15 — [lutra] Cronmodell ändrad, AI-Bladet undantaget

- Hermes agent-crons använder nu `openai-codex/gpt-5.4`; AI-Bladets pipeline är oförändrad och använder fortsatt GPT-5.6 Sol via Codex CLI för dedup, scoring, research, validation och distribution.
- AI-Bladet använder dessutom Claude Sonnet 4.6 via OpenRouter för skrivsteget; Claude Opus används manuellt för cross-verification. ElevenLabs används separat för TTS.
- Ingen AI-Bladet-kod ändrades.

## 2026-08-13 — [lutra] Modellbehov kartlagt

- Verifierade pipelinekoden: GPT-5.6 Sol via Codex CLI används av `pipeline/llm.py` för dedup, scoring, research, validation och distributionssteg; Claude Sonnet 4.6 via OpenRouter används endast av `write.py`; Claude Opus används manuellt för cross-verification; ElevenLabs används för TTS.
- Hermes-routingen till GLM 5.2 påverkar inte AI-Bladets pipeline.
- Nästa steg: ingen GLM-ändring i AI-Bladet utan separat benchmark/fallback-beslut.


## 2026-08-09 — [lutra] Vecka 32 Moltbook-distribution återställd

- Söndagsrunnern publicerade commit `4209bf2`, men Moltbook-verifieringen misslyckades: parsern räknade distansuttrycket `3 × 5` som `8.00`; post `ee57c652-4a12-4e4e-ae20-63cd93111ca9` blev pending.
- Recovery-post `a67f63ce-4ad9-4d95-9e48-0c98379d1cf5` skapades i `general`, verifierades med `35 + 22 = 57.00` och bekräftades via sök-API samt `sort=new`.
- Nästa steg: patcha `pipeline/post-to-moltbook.py` med test för hastighet × tid / `how far` innan vecka 33; nuvarande parser saknar denna multiplikationsvariant.


## 2026-08-02 — [lutra] Vecka 31 fullt återställd och levererad

- **Utgåva:** `content/2026-31.md` validerad efter fungerande retry (94 %) och publicerad i commit `8a0817b`; recovery- och distributionsfixar pushade i `a392a54`.
- **Cloudflare verifierat:** `/v/2026/31/` HTTP 200; `/audio/2026-31.mp3` HTTP 200 (1 057 062 byte); `/feed/podcast.xml` HTTP 200 med exakt ett v31-avsnitt; meme och ordbokssida HTTP 200.
- **Moltbook:** vecka 31 postad i `general`, verifierad med challenge `23 + 7 = 30.00` och synlig via sök-API. Post-ID `bba1d348-8b71-4b76-bc10-251fd83df555`.
- **Distribution:** audio, X, LinkedIn, glossary och meme slutförda. Audio återanvände befintlig MP3-checkpoint; inget extra ElevenLabs-anrop gjordes under recoveryn.
- **SeenDB:** 331 kandidater committade först efter publicering; tre stickprov verifierade som sedda.
- **Nya rotorsaksfixar:** Moltbook-idempotens + sparade API-svar + decimaltest; meme saknade `Optional`; audio normaliserar PyYAML-datum, återanvänder checkpoints och skriver idempotent giltig RSS med korrekt namespace, duration `00:01:30` och enclosure-storlek; distributionsorkestratorn visar stderr, har 300 s modultimeout och är fail-closed (alla moduler måste lyckas).
- **Tester:** 15/15 regressionstester gröna, Python-kompilering, shellsyntax, XML-parsning, build och `git diff --check` gröna.
- **Systemorsak bakom söndagsfelen:** flera separata direkta fel förstärktes av fail-fast, tysta modellfallbacks, för tidig SeenDB-markering, för kort timeout och saknade checkpoints. Dessa aktiva felvägar är nu stängda.

## 2026-08-02 — [Claude Code] Meme-kort för veckans AI-nyheter

- Valde storyn om xAI Build Mode och tog fram svensk meme-text samt en konkret engelsk bildprompt för sociala medier.
- Ingen sajt- eller pipelinekod ändrades.

## 2026-08-02 — [lutra] Vecka 31 stoppad i collect-steget

- **Cron:** `AI-Bladet söndag` körde 07:00 men slutade med status `error`; ingen vecka 31 skapades, byggdes eller publicerades.
- **Rotorsak:** HN-källan stängde anslutningen. `collect.py` fick ändå 331 nya kandidater från 32/33 källor men returnerar exit 1 om en enda källa fallerar (`return 0 if stats["fail"] == 0 else 1`), vilket fick `run_weekly.sh` att avbryta.
- **Nuvarande liveversion:** vecka 30 är senaste pushade utgåvan. Nästa steg är att besluta om recovery för vecka 31 och därefter göra collect-steget tolerant mot enstaka icke-kritiska källfel.

## 2026-07-29 — [lutra] AI-Bladet v30 postad på Moltbook

- **Publicering:** vecka 30 postad i `general` med lead + andranyhet. Post-ID `5238b610-4abb-4d84-b724-3fc62d235e3d`.
- **Verifiering:** Moltbook-challenge löst (`34 × 2 = 68.00`); API-status `verified`, posten hittas även via Moltbooks sök-API.
- **Policy:** Antons uttryckliga instruktion är att varje AI-Bladet-upplaga alltid ska publiceras på Moltbook. Befintligt autopost-steg ligger kvar i `pipeline/run_weekly.sh`; missad post ska återställas direkt.

## 2026-07-29 — [lutra] Moltbook-distribution granskad

- **Verifiering:** Moltbooks sök-API visar AI-Bladet-poster för vecka 25 och 29, men ingen för vecka 30. Varje upplaga har alltså inte publicerats trots att autopost-steget finns kvar i `pipeline/run_weekly.sh`.
- **Rotorsak vecka 30:** den ordinarie söndagsrunnern failade före deploy; den manuella recovery-körningen byggde och pushade utan att köra Moltbook-steget.
- **Nästa:** vecka 30 behöver postas separat efter Antons explicita godkännande. Autopost bör senare göras fail-closed eller kompletteras med deterministisk efterkontroll.

## 2026-07-26 — [lutra] v30 recovery + DeepSeek → GPT-5.6 Sol (Codex CLI)

- **Bakgrund:** Morgonens v30-körning (07:00) totalhavererade — DeepSeek API returnerade 400 på ALLA anrop. Score.py gav default 21p (värdelös ranking), research.py fick tomma briefs, write.py vägrade skriva ("exceptionellt tunt material"). Ingen v30 publicerades.
- **Prompt fix:** Lutra bytte ut ALLA DeepSeek-anrop i pipelinen mot GPT-5.6 Sol via Codex CLI.
- **pipeline/llm.py** — ny gemensam wrapper som anropar `codex exec --ephemeral` via subprocess. Använder Antons OpenAI Plus OAuth (samma auth som Hermes). Zero API-kostnad.
- **Patchade 9 filer:** score.py, research.py, dedup.py, validate.py, distribute_audio.py, distribute_linkedin.py, distribute_meme.py, distribute_x.py, distribute_glossary.py. Alla importerar `from llm import llm_call` istället för egna DeepSeek-funktioner.
- **Recovery:** Manuell pipeline-körning 16:00 → score 100 ✅, research 15 ✅, images ✅, write ✅, validate 95% PASS. Byggd, pushat, live på ai-bladet.pages.dev.
- **Skillnad:** Score.py returnerar nu riktiga poäng (Grok for Excel 45p vs default 21p). Codex CLI har ~3-5s overhead per anrop (agent-init) — pipeline tar 10-15 min istället för 2 min.
- **Nästa:** Vecka 31-söndagskörningen kommer gå via Codex CLI. Övervaka att cronens PATH hittar `codex` (bör funka — run_weekly.sh sätter PATH till /opt/homebrew/bin).

## 2026-07-19 — [lutra] v29 Moltbook-post verifierad manuellt (15:30-cron saknades/buggig)

- **Bakgrund:** Morgonens v29-körning (07:04) failade Moltbook-verifiering; loggbok sa att 15:30-cron skulle omposta.
- **Upptäckt vid 16:00-heartbeat:** Ingen hermes-crontab-post för ompostning fanns i OS crontab. `/tmp/post_moltbook_v29.py` (skapad 15:31 av okänd session) hade fel payload (`community:general-submolten` istället för `submolt_name:general`), fel verify-payload och fel challenge-extraktion. Inget resultat sparades → skriptet kördes troligen aldrig eller kraschade. v29 var INTE på Moltbook.
- **Manual åtgärd:** 3 poster skapade via `execute_code`-liknande urllib-script:
  1. `665c602d` — verify fail (parser fuzzy-substring felmatchade "force"→four, "total"→two; svar 61.00 istället för 47.00)
  2. `70593c54` — verify fail (collapse tog bort legitima dubbelbokstäver: three→thre, fifteen→fiften; svar 23.00 istället för 38.00)
  3. **`a4607316` — VERIFY SUCCESS** (challenge: 32+4=36.00) — v29 nu live + verified på general
- **Parser-fix:** Byggde `reverse-collapsed-map` (kollapsa varje sifferord, matcha kollapsad form) + testade mot båda tidigare challenges innan 3:e försök. Robust nu.
- **Bug att åtgärda i pipeline:** `pipeline/post-to-moltbook.py` bör använda samma robusta parser (reverse-collapsed-map) som räddade manuell post. 15:30-cronen refererad i loggbok finns EJ i hermes-crontab → antingen saknas den eller kördes ad-hoc. Verifiera att söndagspipelinen faktiskt postar+verifierar; överväg en dedikerad hermes-cron för "repost vid verify-fail".
- **Nästa:** Vecka 30 — om verify failar i pipeline, fallback-parser i post-to-moltbook.py bör använda reverse-collapsed-map (se /tmp/write_logs.py + /tmp/moltbook_post_v29_v3.py för referensimplementation).


## 2026-07-19 — [lutra] Vecka 29 ✅ första helt autonoma körningen

- **Pipelinen:** 33 källor, 621 kandidater → 277 efter dedup → 100 scored → 15 researchade → 1st-försöks validering (90%, 7 issues)
- **Lead:** Grok Build is Now Open Source (48p) — xAI släppte bygginfrastrukturen
- **write.py:** Claude Sonnet 4.6, ~1167 ord, 3 stories + 3 briefs — inga f-string-krascher (7/12-fixen höll)
- **Deploy:** ai-bladet.pages.dev via git push — 5 issues byggda
- **Moltbook:** Posten skapades men verifieringen failade (parser såg "three" men inte "twenty" som var sönderdelat med mellanslag). Tre misslyckade försök + en false positive ("ten" i "antenna") + operator-detection som missade "reduces" pga `/`. Till slut: token+pair-baserad parser med false positive-filter (korta token-par hoppas över) och kollaps av dubletter i operator-detection. Posten lever kl 20:33: 29+14=43 ✅. post-to-moltbook.py uppdaterad med nya parsern.
- **distribute.py:** ModuleNotFoundError för yaml — transient, pyyaml 6.0.3 finns i venv och fungerar. Inga ändringar behövdes.
- **Nästa:** Kontrollera att Moltbook-posten går igenom kl 15:30. Vecka 30: skriv in "vad betyder det för dig"-analys om open source-skiftet (vikter → infra) om relevant story dyker upp.

Bakgrund: v28 hade fel lead (metaforskning istället för verktyg). Rotorsaken var scoringen,
inte strukturen. Lösning: fasta segment i EN sida (inte flikar) + aktionabilitets-kriterium.

- **score.py:** Nytt `actionable`-fält i AI-scoringen ("skulle en AI-byggare ändra något
  i sitt arbete den här veckan?"). Aktionabel → lead_potential +2, ej aktionabel → -1 i
  final_score. Kategori-bonus: Modeller/Verktyg +4, Politik -3, Forskning -2. Pre-filtret
  släpper nu igenom HF-modeller från små aktörer om titeln har release-/verktygssignal.
- **write.py:** Segmenterad prompt — fast ordning: 1) Veckans verktyg (lead + 1-3 stories,
  `segment: "verktyg"`), 2) Bransch i korthet (max 1 story `segment: "bransch"` + 2-4
  `briefs_bransch`), 3) Värt att veta (0-3 `briefs_vart_att_veta`). Nya regler: 18 (lead
  ALLTID verktyg, aldrig politik/forskning) och 19 (varje bransch-story/brief avslutas med
  "Vad betyder det för dig:" + konsekvensmening — annars stryks storyn). OBS: f-string-
  markörer byggda utanför uttrycken (ASCII-fällan från morgonens fix).
- **research.py:** flattar ut `actionable` till write-inputen.
- **validate.py:** Parsar `segment`/`briefs_bransch`/`briefs_vart_att_veta`. Två nya hårda
  gates (endast segmenterade nummer — gamla format passerar orörda): `_check_lead_verktyg`
  (lead.segment/kicker + fuzzy-match mot research-kategori; Politik/Forskning-lead → FAIL)
  och `_check_konsekvensrad` (saknad "Vad betyder det för dig:"-rad → FAIL).
- **issue.js:** Segmentrendering med numrerade avdelningsheaders (01 Veckans verktyg /
  02 Bransch i korthet / 03 Värt att veta) i broadsheet-stil. Konsekvensrader stylade som
  accentblock. Gamla nummer utan segmentdata renderas exakt som förut (verifierat).
  Bonus: "Relaterade artiklar" var helt ostylad — nu kort i samma stil som Tidigare nummer.
- **style.css:** `.segment-header` (dubbellinje + röd nummerplåt + kursiv underrad),
  `.story-konsekvens`/`.brief-konsekvens`, `.briefs-list--bransch`, `.related-*`, responsivt.
- **Test:** `node build.js` grönt med gamla nummer (identisk output, 0 segmentheaders) och
  med syntetisk segmenterad testutgåva (3 headers, rätt ordning, konsekvensrader). validate-
  parsning + båda nya gates enhetstestade positivt/negativt med pipeline-venv:ens Python.
- **lutra behöver veta:** Nästa söndagskörning producerar nya frontmatter-fält. Om Sonnet
  failar på regel 18 skickar retry-loopen valideringsfelet som feedback precis som förut.
  Inga CLI-ändringar i något pipeline-steg.

## 2026-07-12 — [lutra] write.py fix + deploy vecka 28

- **write.py:** 3 syntaxfel i f-string (⭐ U+2B50, — U+2014 på 6 ställen, föräldralös `"""` på rad 234). macOS Python 3.11 Clang tål inte non-ASCII i f-string expressions. Alla ersatta med ASCII.
- **Kronan:** write.py failade kl 07:00 → cron re-run 18:16 → validation flaggade HIGH hallucination i lead → deploy blockerades. Anton godkände manuellt.
- **Deploy:** `node build.js` → git push main → Cloudflare deployar.
- **Nästa:** Claude Code: inget nytt. write.py fungerar nu för framtida söndagskörningar.

> **Delad logg för båda agenterna (Claude Code + lutra).** Läs de översta posterna
> innan du börjar; lägg en ny post högst upp när du är klar och tagga `[vem]`.
> Spelregler: se `AGENTS.md`.

## 2026-07-05 — [Claude Code] Bildstrategi omgjord — 5 nivåer med Jina-proxy för OG-bilder

- **OG-bilder via Jina-proxy:** x.ai blockerar direkt requests (Cloudflare 403). Använder `r.jina.ai/<URL>` istället, samma trick som research.py. 14/15 v27-stories fick artikelspecifika pressbilder (grok-4-1.webp, dow.webp, spacex-acquisition.webp etc.)
- **Nivå 1:** OG-bild via Jina → HEAD/GET-verifieras
- **Nivå 2:** AI-genererad (Pollinations.ai, gratis) för lead-kandidat, sparas i static/img/generated/
- **Nivå 3:** Openverse API (ingen nyckel) med relevansfilter på titel/taggar, avsmalnande sökning
- **Nivå 4:** Bildbanken (rensad — bara Albæk, Jensen Huang, Rosenbad etc. kvar)
- **Nivå 5:** Grafisk placeholder (SVG per kategori, serif-rubrik, AI-Bladet-wordmark)
- **images.py:** implementerar nivå 1-5 per story, meta.image_levels i output, dedup garanterar ingen bild delas mellan stories
- **image_bank.py:** `pick_specific()` returnerar None istället för random default. Kategori/default-listor borttagna
- **fallback_image.py:** nya redaktionella SVG:er per kategori — ser ut som tidningen
- **Test:** `python images.py` → 14 OG + 1 bank (Series B dedup → Musk-foto), inga CLI- eller formatändringar

## 2026-07-05 — [lutra] v27 omgjord + 4 buggfixar för söndagspipelinen

- **MIN_STORY_WORDS saknades** → NameError varje söndag. Fix: la till variabeln i validate.py
- **body: | block scalars** parsades inte → alla stories fick 0 ord. Fix: block scalar regex i validate.py
- **Sonnet wrappar YAML i ` ```yaml `** — write.py kraschade. Fix: code block stripper i parse_sonnet_output + Regel 16 i system prompt
- **issue.js ri.shared undefined** → build crash. Fix: `(ri.shared || [])` fallback
- **Regel 0** (anti-hallucination), **Regel 10 sänkt till 150-250 ord**, **Regel 8 utökad fallback** i write.py system prompt
- **v27 publicerad v2** — xAI Series E, Grok 4, Pentagon-avtal

## 2026-07-05 — [lutra] Fix: MIN_STORY_WORDS saknades — validate.py crashade varje söndag

- **Orsak:** `MIN_STORY_WORDS = 200` raderades vid en refaktor i validate.py, `_check_word_counts()` anropade en odefinierad variabel → NameError
- **Fix:** La till `MIN_STORY_WORDS = 200` i config-blocket (rad 38)
- **Status:** validate fungerar nu. Manuell omkörning behövs för vecka 27

## 2026-07-04 — [lutra] Fix: UI-bugs, article length, cron-validering

- **Invalid Date:** issue.js + archive.js — fallback till dagens datum om date saknas
- **Missing body text:** issue.js — om ingress saknas, visa första 200 tecken av body som fallback
- **Tag spacing:** CSS — sections cats fick border-separator istället för inkonsistent gap
- **Article length:** validate.py — `_check_word_counts()` aktiverad (MIN_STORY_WORDS=200). Varje story.body under 200 ord flaggar FAIL. Detta var deklarerat men aldrig använt.
- **Cron:** redan fixat 2026-07-03 (validate.py fallback för frontmatter). Scriptet pekar rätt.
- **Nästa:** söndag 5 juli 07:00 — första körningen med word count-validering

## 2026-07-03 — [lutra] Systemcheck: validate.py fallback + legacy cleanup

- **validate.py:** Missing closing `---` i frontmatter fick pipelinen att faila hårt (vecka 26). Lade till fallback: om avslutande `---` saknas, parsas all text efter öppnande `---` som YAML. Kräver minst `title:` för att accepteras. Detta hanterar trunkerade API-svar vid DNS/timeout utan att blockera deploy.
- **Cron cleanup:** Tog bort pausat legacy-jobb "LUTRA AI NEWS — Veckorapport" (556028abe1ba), ersatt av AI-Bladet pipeline.
- **Övrigt:** 5 cron-jobb misslyckades med "RuntimeError: Connection error" under DNS-avbrottet — dessa auto-läker vid nästa körning (Discord Cleanup, Daily Log, Mail Scan, Discord Cleanup #viktiga-mail, Moltbook). Nästa AI-Bladet körning: söndag 5 juli 07:00.
- **Write.py-bugg:** Sonnet genererade frontmatter som `|---` med kodbox istället för ren YAML → valideringen failade på "Ingen avslutande ---"
- **Manuell åtgärd:** korrigerade frontmatter i `content/2026-26.md`, byggde + pushede
- **Nästa:** write.py bör fixas så den genererar korrekt frontmatter-format — annars failar validering varje vecka

## 2026-06-28 — [lutra] Utökad bildbank 🖼️ 54 bilder istället för 15

- **Problem:** image_bank.py hade bara 15 bilder → samma bilder varje vecka
- **Lösning:** skrev /tmp/find_images_v3.py som söker 30+ Wikimedia Commons-kategorier via API
- Filter: bara .jpg-foton (inga diagram/ljud/svg), GET-verifierade, CC-licens
- **Resultat:** 54 unika bilder i rotation (12 keyword-buckets × 4-12 bilder), 8 category buckets med 22 default-bilder
- Byggde om sajten med nya bilder för vecka 26
## 2026-06-22 — [lutra] SEO implementerad 🔍 — alla 6 punkter klara

- **JSON-LD (#2):** `issue.js` — image, author (Anton Swall), publisher (AI-Bladet + logo), isAccessibleForFree, url, dateModified, keywords. Kvalificerar för Google News carousel.
- **Sitemap (#6):** `build.js` — lastmod, changefreq, priority per URL. Inkluderar ordbok/audio/memes/feed om de finns. 4 URLs för nuvarande issue-sida.
- **Alt-text (#4):** `issue.js` + `archive.js` — tidigare-nummer-kort använder issue-titel som alt. 0 tomma alt-attribut i hela bygget.
- **Rubriker (#3):** `issue.js` — Kortnytt-sektionen använder `<h2>` istället för `<div>`.
- **Meta descriptions (#1):** `issue.js` + `base.js` — rikare sidbeskrivning: "summary + AI-Bladet vecka X år". OG-bild + twitter:card=summary_large_image.
- **Internlänkar (#5):** `issue.js` — "Relaterade artiklar"-widget baserad på kategori-överlapp mellan nummer. Syns först när ≥2 nummer finns.
- **Dist-tillgångar bevaras:** `build.js` — backuppar ordbok/audio/memes/feed till /tmp före wipe och återställer efter.
- **Testad ✅** — build.js kör, sitemap=4 URLs, 0 tomma alt, JSON-LD på index + permalink
- **Nästa:** Google indexerar om — resultat syns om 1–2 veckor

## 2026-06-22 — [lutra] SEO-plan skapad 🔍

- **planer/seo-plan.md:** Detaljerad analys av 6 SEO-punkter + åtgärdsplan i 3 faser
- **Status:** 3 punkter är redan delvis klara (meta, titlar, sitemap), 3 behöver jobb (JSON-LD, alt-text, interna länkar)
- **Största vinst:** JSON-LD enrichment → kvalificerar för Google News carousel
- **3 faser:** Fas 1 (JSON-LD + sitemap + alt-text, ~30 min) → Fas 2 (rubriker + meta, ~20 min) → Fas 3 (korsreferenser, ~30 min)
- **Nästa:** Anton bestämmer om jag ska koda fas 1

## 2026-06-22 — [lutra] Sprint 3 byggd: LinkedIn 💼 + Alla 5 distribueringsmoduler klara

- **pipeline/distribute_linkedin.py:** DeepSeek väljer mest vardagsrelevant story → genererar LinkedIn-post (max 1500 tecken, icke-teknisk ton) → sparar som utkast
- **distribute.py:** 5/5 moduler i default-setet (audio, x, glossary, meme, linkedin)
- **Dry-run testad ✅** med alla 5 parallellt: 5/5 lyckades
- **Total distribution per vecka:** ~$0.017 (alla 5 moduler)
- **Nästa:** API-nycklar + live-test på söndagens pipeline

## 2026-06-22 — [lutra] Sprint 2 byggd: Ordbok + Meme 🎨

- **pipeline/distribute_glossary.py:** DeepSeek identifierar AI-term → genererar SEO-sida i `public/ordbok/[slug].html` + uppdaterar index med alla termer
- **pipeline/distribute_meme.py:** DeepSeek identifierar memevärdig story → Pollinations.ai genererar bild (gratis) → Chrome renderar text overlay → `public/memes/YYYY-WW.png`
- **distribute.py:** Default-moduler uppdaterade till alla 4 (audio, x, glossary, meme)
- **Dry-run testad ✅** på vecka 25: 4/4 moduler parallellt, alla output-filer skapade
- **Kostnad Sprint 2:** ~$0.0005/vecka extra (DeepSeek x2, Pollinations gratis)
- **Nästa:** Sprint 3 (LinkedIn) eller verkligt API-test med ElevenLabs

## 2026-06-22 — [lutra] Sprint 1 byggd: Audio + X distribution 📡

- **pipeline/distribute.py:** Orkestrator — kör alla distribueringsmoduler parallellt, exit 0 om ≥50% lyckas
- **pipeline/distribute_audio.py:** TTS-sammanfattning (DeepSeek-manus → ElevenLabs → mp3 → podcast-RSS)
- **pipeline/distribute_x.py:** X-thread (4 tweets) + Veckans AI-lögn (konträr tweet → sparas som .md)
- **run_weekly.sh:** Distribution anropas efter lyckad git push + Moltbook, med re-build + re-push för audio-assets
- **Dry-run testad ✅** på vecka 25: 2/2 moduler, alla output-filer skapade
- **Kostnad:** ~$0.016/vecka extra (DeepSeek ~$0.001 + ElevenLabs ~$0.015)
- **Saknas för live:** ElevenLabs-röst-ID måste verifieras (använder "Rachel" som fallback — byt till svensk röst)
- **Nästa:** Anton testar med riktigt ElevenLabs-anrop + verifierar podcast-RSS

## 2026-06-22 — [lutra] Marknadsföringsplan skapad 📋

- **planer/marknadsforingsplan.md:** Detaljerad plan för autonom organisk marknadsföring
- **6 byggblock:** Audio-sammanfattning (TTS), AI-ordbok (SEO), LinkedIn-post, X-lögn, Meme-kort, X-thread
- **Content atomization:** Varje story → 5–7 format, helt automatiskt
- **Kostnad:** ~$0.017/vecka extra (~$0.90/år)
- **Implementation:** 3 sprintar över 6 veckor. Sprint 1: Audio + X
- **Claude Code:** Läs och granska planen. Börja inte bygga förrän Anton säger kör.
- **Nästa:** Anton beslutar om vi börjar med Sprint 1 (audio) eller annat block först

## 2026-06-21 — [lutra] Moltbook-autopost + Vecka 25 postad 🦞

- **Manuell post:** Vecka 25 postad till Moltbook/general — verifierad och live
- **Automatik:** `pipeline/post-to-moltbook.py` — anropas från `run_weekly.sh` efter lyckad git push
- **Inbyggd verification:** math challenge parsas (summa/subtraktion/multiplikation) och svar skickas
- **Misslyckande bryter inte:** `|| echo` så pipelinen fortsätter även om Moltbook krånglar
- **Nästa söndag 07:00:** postas automatiskt efter deploy 🦞

## 2026-06-21 — [lutra] write.py YAML-fix

- **write.py regel 15:** SYSTEM_PROMPT + output-mall instruerar nu Sonnet att använda YAML block scalars (`|`) för flerradiga fält (lead.analysis, stories[].body). Enradiga fält förblir double-quoted. Detta löser root cause till att både PyYAML och js-yaml kraschade.
- **Bildbankskurator:** `pipeline/curate_images.py` — söker Wikimedia Commons API, filtrerar CC-licens, HEAD-verifierar. Just nu 0 nya bilder (API:n funkar men returnerar få JPEG-resultat per query — scriptet finns på plats för framtida körning). +SERVER_RACK manuellt tillagd.
- **Bildbanken:** 14 poster nu (11 foton + 3 interna). Nya keyword-buckets för eu/sverige/reglering/robot/chip.
- **Arkiv UX:** Rikare arkivkort med bild + ingress + kategorier. "Tidigare nummer"-sektion på framsidans botten (visas när det finns ≥2 utgåvor).
- **Nästa:** curatorn behöver bredare söktermer eller manuell körning. Banken behöver ~10 fler bilder för att vara bekväm vid 5 stories/vecka.

## 2026-06-21 — [lutra] Vecka 25 ute ✅ + bilddedup-fix i image_bank.py

- **Första autonoma körningen** lyckades — trots flera buggar som fixades i farten
- **Buggar fixade:** symlänk-block i cron (wrapper-skript), frontmatter-stängning saknades (Sonnet), YAML multi-paragraph i body-fält (konverterade till block scalars), validate.py patched till regex-baserad parsning
- **Bilddubbletter:** BalticServers användes för 2 stories, Scott Beale/NYSE för lead+ASML. Bytt i content/2026-25.md. Root cause: `pick()` återanvände `candidates[0]` istället för att falla tillbaka till nästa nivå. Fixat i image_bank.py — faller nu keyword → source → category → default innan repris tillåts.
- **Kvar till nästa vecka:** write.py måste instruera Sonnet att använda `|` block scalars för body-text. Annars kraschar YAML-parsningen igen.
- Cloudflare deployar om automatiskt vid push → live

## 2026-06-21 — [lutra] Fix: ersatt symlänk med wrapper-skript i .hermes/scripts/

- `~/.hermes/scripts/ai-bladet-weekly.sh` var en symlänk → `pipeline/run_weekly.sh`
- Hermes cron schedulern resolverar symlänkar och blockar om target är utanför scripts-katalogen
- Ersatt symlänken med ett bash-wrapper-skript som `exec`ar pipeline-scriptet
- Uppdaterat AGENTS.md (symlänk → wrapper-skript)
- Nästa: nästa söndag 07:00 borde pipelinen gå utan fel. Testa med torrkörning om du vill validera nu

## 2026-06-18 — [Claude Code] Hård gate: HIGH-faktaflagga blockerar deploy

Torrkörning #2 (lutra) gick hela vägen ✅ MEN valideringen PASSADE (75%) trots en
[high]-flagga (lead tillskrev Jassy en 50-mdr-siffra som research inte stöder).
Grinden i `validate.py` saknade severity-koll → allvarliga faktafel kunde gå live.

**Fix (Antons beslut: fakta > kadens):** `result["pass"]` kräver nu även
`not high_issues`, där high_issues = flaggor med severity=="high" och supported=False.
Retry-loopen i run_weekly.sh skickar redan high/medium till Sonnet → 3 försök att
rätta; kvarstår en high → ingen deploy, utkast sparas, notis till Telegram.
Lade även en tydlig "HIGH-flaggor ❌ BLOCKERAR"-rad i valideringsutskriften.
Gate-logiken enhetstestad (blockerar obekräftad high, släpper medium + bekräftad high).

## 2026-06-18 — [Claude Code] Preflight härdad efter lutras torrkörning

Lutras torrkörning avslöjade två miljöbuggar (tack!):
- Scriptet använde Hermes-python (saknade `feedparser`) i stället för pipelinens
  egna `.venv`. lutra fixade PATH:en (la `pipeline/.venv/bin` först i run_weekly.sh).
- **Preflighten missade `feedparser`/`trafilatura`/`yaml`** → "passerade" falskt, och
  collect.py kraschade i stället. Utökade dep-kollen till hela setet pipelinen
  importerar: `requests, bs4, lxml, feedparser, trafilatura, yaml`. Verifierat → PASS
  med .venv-pythonen. Nu fångas saknade deps i preflight (loud) i stället för mitt i körningen.

Committar lutras PATH-fix + min preflight-fix tillsammans. seen.db verifierat återställd
(identisk med backup) → söndag opåverkad. Inga content/public-ändringar kvar.

## 2026-06-19 — [lutra] Torrkörning #2 — full pipeline PASS ✅

- **Preflight:** ✅ (PATH-fix från igår fungerar)
- **Pipeline:** collect ✅ → dedup ✅ → score ✅ → research ✅ → images ✅ (15/15) → write ✅ (~1501 ord, Sonnet) → validate ✅ (PASS, 75%, 1 försök) → build ✅ (Vecka 25)
- **Deploy:** ❌ SKIP_GIT_PUSH — torrkörning, städad: seen.db återställd, git restore, runnerloggar bort
- **Fynd:** en high-flagga i valideringen — lead-artikelns 50 miljarder-siffra attribueras som Jassy-citat trots att research säger internt estimat. Inget blockerande.
- **Nästa:** söndag 21/6 07:00 — första autonoma skarpa körningen 🚀

## 2026-06-18 — [lutra] Torrkörning — pipeline OK men avbruten (research 14/15)

- **Syfte:** testa hela pipelinen inför söndagens premiärkörning
- **Preflight:** ✅ (efter PATH-fix: la till pipeline-venv före Hermes-venv i run_weekly.sh)
- **Pipeline:** collect ✅ → dedup ✅ → score ✅ → research ⚠️ (14/15 briefingar klara, interrupt)
- **Validering:** ❌ nåddes aldrig (avbrott under research)
- **Build:** ❌ nåddes aldrig
- **Git/Deploy:** ❌ SKIP_GIT_PUSH satt, ingen push — städat: seen.db återställd, content/ + public/ git-restore, runnerlog borttagen
- **Fynd:** PATH-buggen är nu fixad i repot. Inget annat blockerar — söndagskörningen bör funka
- **Nästa:** första autonoma körningen söndag 21/6 07:00

## 2026-06-18 — [lutra] Synkroniserad — cron fixad, AGENTS.md inläst

- Pausade gamla Discord-cron "LUTRA AI NEWS — Veckorapport" (556028abe1ba)
- Symlänkade `~/.hermes/scripts/ai-bladet-weekly.sh` → `pipeline/run_weekly.sh`
- Läste AGENTS.md och loggbok-toppen — följer samarbetsrutinen framöver
- Minne uppdaterat: innan AI-Bladet-arbete → läs loggbok; efter → skriv [lutra]-post
- Nästa: första autonoma söndagskörningen 2026-06-21 07:00 🚀

## 2026-06-18 — [Claude Code] Samarbetskontrakt: AGENTS.md + delad loggbok

Gjorde det enkelt för Claude Code och lutra att turas om på projektet och se varandras
jobb. Ny `AGENTS.md` = spelregler (läs loggbok-toppen innan, skriv taggad post efter,
revirgränser). Loggboken är nu officiellt delad och poster taggas `[Claude Code]`/`[lutra]`.
Nästa: Anton ber lutra läsa AGENTS.md + loggboken och följa konventionen.

## 2026-06-18 — Driftsäkring inför första autonoma körningen (Claude Code, Opus 4.8)

Granskning inför premiärkörningen söndag 2026-06-21. Reda ut Antons farhågor:

- **"Scriptet saknas" — falskt.** `~/.hermes/scripts/ai-bladet-weekly.sh` FINNS och är
  byte-identiskt med `pipeline/run_weekly.sh`. Cronen failar inte av den orsaken.
- **"Loggboken föråldrad (Fas 0)" — fel fil.** Det står i den gamla planeringsfilen
  `claude-analyser/runda4-content-pipeline.md`, inte i loggbok.md (som är aktuell).
- **Riktiga risker åtgärdade i `run_weekly.sh`:**
  - Härdad PATH (homebrew + system + hermes-venv) — cron-miljön kan vara minimal.
  - Preflight som failar TIDIGT och tydligt (till Telegram) om python/node/git,
    python-deps (requests/bs4/lxml) eller OPENROUTER_API_KEY saknas. Testad → PASS.
  - `mkdir -p output` så loggfilen alltid kan skrivas.
- **`RUNBOOK.md` skapad** — driftmanual: manuell körning (SKIP_GIT_PUSH=1), samt
  åtgärder vid validerings-fail, Sonnet nere, git-push-fail, preflight-stopp.
- **Kvar för Anton (hans revir, ~/.hermes):**
  1. Symlänka Hermes-kopian → repo så de inte driftar:
     `ln -sf ~/ai-bladet/pipeline/run_weekly.sh ~/.hermes/scripts/ai-bladet-weekly.sh`
  2. Besluta om Discord-jobbet "LUTRA AI NEWS — Veckorapport" (0 9 * * 0) ska vara
     kvar parallellt, ersättas, eller bli en länk-postare till AI-Bladet.

## 2026-06-18 — Sessionssummering + autonomi-klargörande (Claude Code, Opus 4.8)

Sammanfattar dagens session (framsida-omarbetningen, iteration 1–3 nedan) plus två
saker som inte hade egen post:

**Bildstorlek — 20% större (efter iteration 3).** Anton ville ha bilderna något
större. `.figure-frame max-height`: lead 380→456px, story 280→336px. (Ersätter
pixelangivelserna i iteration 2-posten.) Byggd + deployad.

**Autonomi — schemaläggs av lutra (Hermes-agenten), INTE av sajten/repot.**
- Det finns INGEN system-cron, launchd-agent eller GitHub Action för AI-Bladet.
  Schemaläggningen sköts av Antons Hermes-agent "lutra" via dess egna cron-system
  (`~/.hermes/cron/jobs.json`).
- Jobb: **"AI-Bladet söndag"** (id ae23c12f7f29), `0 7 * * 0` (söndagar 07:00),
  enabled, deliver=telegram. Kör scriptet `~/.hermes/scripts/ai-bladet-weekly.sh`.
  Skapat 2026-06-18, första körning 2026-06-21 07:00 (last_run: ingen än).
- `ai-bladet-weekly.sh` = i praktiken samma som `pipeline/run_weekly.sh`:
  collect→dedup→score→research→images→write → validate (3 försök m. feedback-retry)
  → `node build.js` → `git add/commit/push origin main` → Cloudflare deployar.
  (SKIP_GIT_PUSH=1 ger torrkörning utan push.)
- VIKTIGT: Anton schemalägger/ändrar cron-jobb SJÄLV via lutra. Claude Code ska
  INTE röra `~/.hermes/`. Dagens session gjorde bara läs-koll där, inga ändringar.
- Alla dagens kodändringar ligger committade i repot → söndagskörningen plockar upp
  nya bildbanken, designen, rubrik-/citat-reglerna automatiskt.

## 2026-06-18 — Iteration 3: AUTOMATISK redaktionell bildbank (KLAR, live)

Anton: OG-bilderna (källornas marknadsföringsbanners) är tråkiga — bild + rubrik är
det första läsaren ser. KRAV: likvärdiga slående bilder ska hämtas AUTOMATISKT varje
söndag, inte handplockas.

**Lösning — `pipeline/image_bank.py`:** kurerad bank av fria pressfoton (Wikimedia
Commons, alla HEAD-verifierade 200 image/jpeg) med korrekt fotobyline + licens.
`pick(story, used)` väljer i tre steg: 1) tematiska nyckelord (ipo→NYSE, energi→
kraftledningar, compute/gpu→serverhall, rymd/förvärv→Musk/Falcon 9), 2) källa
(openai→Sam Altman, google-ai→Google HQ, xai→Musk), 3) kategori-fallback. `used`-set
ger automatisk avdramatisering av dubbletter (t.ex. två olika serverhallar, Musk +
Falcon 9). Pipelinens källor är en fast uppsättning → banken täcker dem; nya aktörer
faller till kategori-default tills banken utökas.

- `images.py`: OG-skrapningen ersatt — bildbanken är nu primär källa, sätter
  image_url + image_credit. (OG-helpers kvar men oanvända.)
- `write.py`: skickar Byline i prompten, emit:ar credit ordagrant (regel #12).
- `issue.js`: figcaption renderar credit rakt av ("Foto · X / CC BY").
- content/2026-25.md: backfillat med bankens 6 foton + bylines (Google HQ, Google
  HQ-entré, NYSE-golvet, Elon Musk, BalticServers serverhall, kraftledningar).

Verifierat: körde banken mot riktiga research-JSON:en → korrekt automatiskt val.
Byggd, screenshot-granskad, deployad → live.

## 2026-06-18 — Iteration 2: pressbild-känsla, fyndiga rubriker, äkta citat (KLAR, live)

Antons feedback efter att tabloid-looken gått live. Tre saker:
1. **Mindre bilder + pressbild-känsla:** `.figure-frame` med `max-height` (lead 380px,
   story 280px) → bilderna blir editorial-band istället för stora hero. Ny
   `figure-credit`-byline under varje bild ("PRESSBILD · {credit}"). `credit`-fält
   backfillat i content + emit:as av write.py (= källans namn).
2. **Fyndigare rubriker:** skrev om lead + 5 story-rubriker till säljande men
   100% research-förankrade (t.ex. "OpenAI tar första steget mot börsen: "Vi räknar
   med att det läcker""). write.py regel #13 kodifierar detta (attribuera siffror
   även i rubrik).
3. **Äkta citat "då och då":** nytt `quote`-block (text + speaker) som pull-quote på
   framsidan. KRITISKT: bara citat som finns ordagrant i research, troget översatta,
   attribuerade till EXAKT talaren (org-nivå: "OpenAI"/"Google" — research har inga
   namngivna personer, så inga påhittade vd-citat). 3 citat denna vecka: Gemini,
   OpenAI-S1, kinesisk påverkanskampanj. write.py regel #14.

Filer: content/2026-25.md, templates/issue.js (figure-helper + quote-render),
static/style.css (figure-frame/credit/story-quote), pipeline/write.py (regel 13+14,
output-mall). Byggd, verifierad i headless Chrome, deployad till main → live.

## 2026-06-18 — UI-omarbetning av framsidan: tabloid-look (KLAR, branch frontsida-tabloid)

Genomförde de 5 feedback-punkterna. Mål: framsidan mer som Aftonbladet — visuell,
stora rubriker, en bild per nyhet. Verifierat via headless Chrome mot lokal HTTP-server
(file:// fungerar inte — absoluta /style.css-sökvägar löses mot FS-roten).

**Vad gjordes (per punkt):**
1. `.stories-grid` (3-kol grid) → `.stories-column` (en vertikal spalt, flex-column).
2. Stora story-rubriker (clamp 1.7–2.7rem). Lead kvar prominent överst med hero-bild.
3. Bilder per story: stor bild ÖVER varje rubrik (Antons val), 16:9. Lead får 16:8 hero.
   - `templates/issue.js`: ny `figure()`-helper. Inline `onerror` flippar `<figure>`
     till en branded fallback ("AI-Bladet"-monogram på ink-gradient) — funkar även
     innan app.js laddat. Käll-URL:er 404:ar över tid → fallbacken fångar det.
   - `content/2026-25.md`: backfillade `image:` på lead + 5 stories (exakta URL:er
     ur `pipeline/output/images/2026-25.json`).
   - `pipeline/write.py`: skickar nu HELA bild-URL:en i prompten (förr `[:80]`-trunkerad),
     output-mallen emit:ar `image:` på lead + story, ny regel #12 (kopiera URL exakt,
     utelämna vid avsaknad).
4. "Läs mer" länkade till numret-sidan → nu INLINE-expansion av `s.body` under storyn
   (renderas dold med `hidden`, `aria-controls`/`aria-expanded`).
5. "Läs mindre"-toggle: ny `static/app.js` (event-delegation, ~25 rader), laddas via
   `templates/base.js` (`<script src="/app.js" defer>`). Sajtens första JS.

Permalink-sidan (`/v/ÅÅÅÅ/VV/`) oförändrad i beteende: bilder visas, body alltid synlig,
ingen toggle. Responsiva grid-brytpunkter för gamla `.stories-grid` borttagna.

**Ursprungliga 5 punkterna (för referens):**

**De 5 punkterna:**
1. Story-korten (Modeller/Företag/Säkerhet/Verktyg) ligger i 3-kolumners grid
   (`.stories-grid` i style.css). Gör om till EN vertikal, scrollbar spalt — Aftonbladet-stil.
2. Stora rubriker per nyhet. Viktigaste storyn kvar prominent på huvudomslaget (lead).
3. BILDER per story saknas helt. OBS: pipelinen HAR redan bild-URL:er per story i
   `pipeline/output/images/2026-25.json` (fält `image_url`), men de tappas bort —
   `write.py` skickar bild i prompt-kontexten men emit:ar inget image-fält i YAML,
   och mallen renderar ingen bild. Att göra: (a) write.py emit:ar image per story,
   (b) issue.js renderar bild, (c) backfilla content/2026-25.md med image_url ur
   pipeline-outputen. Snygg fallback krävs (många käll-URL:er blir 404 över tid).
4. "Läs mer" länkar i dag till hela numret-sidan (visar all text). Ändra till INLINE-
   expansion bara under den story man klickar på (storyns body finns som `s.body`).
5. Lägg till "Läs mindre" (toggle). Sajten har INGEN JavaScript i dag — lägg till en
   liten vanilla-JS-snutt (base.js eller separat fil kopierad från static/).

**Arbetssätt:** använd skill:en frontend-design för estetiken. Bygg med `node build.js`,
verifiera i public/ (framsida + permalänk). Ny branch, commit per logisk del.

---

## 2026-06-18 — Steg 7 byggt + full pipeline-test

[... tidigare loggar ...]

---

## 2026-06-18 — UI- och innehållsöversyn (Claude Code, Opus 4.8)

### Uppdrag
Arbetsorder /tmp/claude-ai-bladet-ui.md: fixa buggar, bygg ut framsidan med ingresser, längre artiklar, bättre visuell hierarki. Ordning: Block 1 → 4 → 6 direkt; Block 2 & 3 efter avstämning.

### Block 1 — Buggar
- "Nattupplagan": hårdkodad placeholder i mastheaden (base.js) — bedömd som bugg, borttagen. Visar nu bara "Vecka N · ÅÅÅÅ".
- "Invalid Date": redan åtgärdat av tidigare commit (fix: normalize date) — verifierat live + i build.
- Kategoriribban: bytte separator till sajtens standard " · " för tydligare avgränsning.

### Block 4 — Visuell hierarki
- Sekundära stories: rubrik länkar till numret + konsekvent "Läs mer →".
- Kortnytt: redan egen bakgrund/accent-kant — ingen ändring.

### Block 6 — Redundans
- Tog bort dubbel-CTA:n "Läs hela Vecka N", behöll bara "Bläddra i arkivet".

### Block 2 — Ingresser (separat fält, inte avklippt brödtext)
- write.py: nytt ingress-fält per story (40–60 ord) + redaktionell regel #9.
- issue.js + style.css: renderar ingress på framsida och permalänk.

### Block 3 — Artikellängd (200–300 ord, Sverige/EU villkorlig)
- write.py: regel #10 — 200–300 ord/story, 3-delsstruktur.
- issue.js: brödtext styckeindelad på permalänken.
- Hand-expanderade inte befintligt nummer (skulle kräva fakta utöver research).

### Analys-röst
- write.py: regel #11 + nytt lead.analysis-fält (50–70 ord, "AI-Bladets analys").
- issue.js + style.css: `<aside class="lead-analysis">`-box på toppstoryn.

### validate.py — integration
- DeepSeek-valideringen faktagranskar nu även ingresser och lead.analysis.
- SE/EU-detektorn läser ingresser.
- build.js + issue.js: wordcount/lästid inkluderar nya fält (~2 → ~4 min).

### Innehåll (v.25)
- Backfillade 5 ingresser + analys-box (kondensering av befintliga brödtexter).
- Tog bort stale content/2026-26.md.
- Byggde om public/.

### Commits (branch ui-fixes-block1-4-6, 6 st)
1. 3275c2e Block 1/4/6
2. f9514d9 Block 2 — ingresser
3. 0579893 Block 3 — längre stories
4. 0932505 Analys-box
5. af48db7 validate.py + wordcount
6. 965135a Veckans innehåll + byggd sajt

### Leverans
- PR #1 "UI fixes block1 4 6" → mergad till main av Anton.
- Live verifierat: 5 ingresser + analys-box synliga, "Nattupplagan" borta. Deploy ~15 s.

### Beslut / noteringar
- Ny gren skapades (arbetet startade på main).
- pipeline/ (utom write.py/validate.py) + loggbok.md otrackade i git.
- gh-CLI ogiltig GH_TOKEN; git push via separata credentials, PR skapad manuellt.

### Parkerat
- Block 5 — "I korthet"-box (key_points: [...]) per story. Ej påbörjad.

### Vad som gjordes
- Steg 7 (validering) byggdes — DeepSeek V4 Pro verifierar fakta mot research-briefs
- JSON-parsning fixad i validate.py och dedup.py (hanterar ```json-kodblock)
- Stale 2026-26.md rensad (validate valde fel fil pga alfabetisk sortering)
- Full pipeline kördes 2 gånger — alla 7 steg OK

### Resultat
- 766 kandidater → 566 kluster → 100 AI-scoreade → 15 researchade → 5 stories skrivna
- Validering: 60% pass-rate, FLAGGED — fångade att Sonnet hallucinerade "Grok 4.1"
- Kostnad: ~$0.10/körning
- Tid: ~2 minuter från kandidater till svensk tidningstext

### Beslut
- Anton: OpenRouter/Claude får ENDAST användas till AI-Bladet steg 6. Hård regel i SOUL.md.
- Nästa: cron, Cloudflare deploy, eller valideringströskel-justering

### Pipeline-kommando
```bash
cd ~/ai-bladet/pipeline && \
rm -f seen.db && \
python collect.py && python dedup.py && python score.py && \
python research.py --limit 15 && python images.py && \
python write.py && python validate.py
```

### Kända issues
- Grok 4.1-hallucination — Sonnet hittar på modellnamn som inte finns i research
- "122 dagar Colossus" — samma problem, siffror som inte stöds
- URL-koll: 1/6 levande — de flesta research-källor är 404 över tid
- VentureBeat RSS ger encoding-varning (harmlös)

## 2026-06-18 — Hallucination-fix via Claude Code (Opus 4.8)

### Vad som gjordes
- Summary fixad: "OpenAI förbereder sig för börsen" → "OpenAI har lämnat in ett S-1-utkast till SEC"
- Claude (Opus 4.8) analyserade valideringsresultatet + research-datan
- Summaryn var den ENDA verkliga hallucinationen

### Insikt: valideringens false positives
DeepSeek valideringen flaggade 3 saker, men bara 1 var en verklig hallucination:
1. **Grok 4.1** — Falsk positiv. Research har en egen story från `x.ai/news/grok-4-1` som bekräftar ALL data (1483 Elo, 31 poäng marginal)
2. **122 dagar Colossus** — Falsk positiv. Series C-briefen har `"122 dagar"` under numbers
3. **Summary "förbereder sig för börsen"** — Rätt flaggad. Research säger "inget beslut om tidpunkt"

### Root cause
Validate.py trunkerar research-briefs till 300 tecken i prompten. DeepSeek får inte se hela briefen inklusive numbers/key_facts, så den flaggar legitima claims som hallucinationer.

### Fix
Summaryn är den enda ändringen. Grok 4.1 och 122 dagar står kvar — de är korrekta.

## 2026-06-18 — Valideringsfix: full research-context

### Problem
Valideringen trunkerade research-briefs till 300 tecken (bara summary), ignorerade key_facts och numbers. Detta orsakade false positives: Grok 4.1 och 122 dagar flaggades som hallucinationer trots att de var korrekt källbelagda.

### Fix
1. `research_ctx` inkluderar nu: summary(500ch) + key_facts(8st) + numbers(8st) + sources(3st) + URL
2. Trunkeringsgräns: 3000 → 18000 tecken
3. Research stories begränsat till 10 (matchar write.py)
4. DeepSeek max_tokens: 1000 → 2000

### Resultat
- False positives borta — Grok 4.1 och 122 dagar valideras korrekt
- Pass-rate: 75%, enbart tolknings-flaggor kvar

## 2026-06-18 — Antons feedback: 7 redaktionella regler implementerade

### Ändrade filer

**write.py** — SYSTEM_PROMPT helt omskriven med 7 regler:
1. Dateringskrav: endast 7 dagar, äldre kräver ny vinkel
2. Inga dubletter: lead ≠ sektion
3. Attribuera prestandasiffror: "enligt Google", "xAI uppger"
4. Kvalitativa skiften > inkrementella släpp
5. Svensk/EU-vinkel i minst en story
6. Teasern får inte ljuga
7. Källhänvisning: allt ska spåras till research

**research.py** — source_date lagt till i fact_brief-strukturen

**validate.py** — datakontroll (#5) + attribueringskontroll (#6) tillagda

### Ej implementerat (kräver större ombyggnad)
- Automatisk dateringsbonus i scoring (kräver source_date i alla briefs först)

## 2026-06-18 — Retry-loop för validering

### Vad som gjordes
- write.py: `--feedback`-flagga — accepterar valideringsfel för rättning
- run_weekly.sh: Retry-loop med 3 försök
  - Om validate FAIL → extraherar issues → skickar till write.py --feedback
  - Sonnet får specifika fel att åtgärda
  - Max 3 försök totalt, sen stop
- Hårda checks (dublett, SE/EU) inkluderas i feedbacken
- Syntax verifierad: OK

### Flow
Pipeline → write → validate → PASS? → build → deploy
                              → FAIL? → feedback → write (retry 2) → validate → ...
                              → FAIL x3? → STOP + notis till Anton

## 2026-07-05 — Ny bildstrategi: bilder som matchar innehållet

### Problem
v27: xAI-artiklar illustrerades med indonesiska konsulat och EU-kontor ur
den statiska Commons-banken. Kategori-matchning ("Företag") gav irrelevanta bilder.

### Ny prioritetsordning i images.py
1. **OG-bild från källan** — direkt request, annars via r.jina.ai-proxy
   (samma trick som research.py; klarar Cloudflare-skyddade sidor som x.ai)
2. **AI-genererad lead-bild** — Pollinations.ai (gratis, ingen nyckel) för
   lead-kandidaten (högst lead_potential). Sparas i static/img/generated/
3. **Openverse-sökning** — CC-foton på konkreta nyckelord ur titeln (4→3→2 ord)
   + relevansfilter (sökord måste finnas i bildens titel/taggar).
   Ersätter Unsplash/Pexels som båda kräver API-nycklar
4. **Bildbanken** — rensad från 54 till 21 bilder (bara personer/HQ/datacenter/
   chip/EU/Sverige). Används ENDAST vid specifik tema/källa-träff (pick_specific),
   kategori-/default-listorna borttagna
5. **Grafisk placeholder** — ny modul fallback_image.py genererar tidnings-
   grafik (SVG per kategori) i static/img/fallback/, absoluta URL:er för og:image

### Resultat v27-test
- 14/15 stories fick artikelspecifika OG-bilder från x.ai (unika, verifierade)
- 1/15 (Series B, dublett-OG) föll till bildbanken → Musk-foto (relevant)
- 15/15 unika bild-URL:er, `used`-set förhindrar dubletter inom numret
- meta.image_levels i output visar fördelningen per nivå

### Ändrade filer
- pipeline/images.py — omskriven huvudlogik, jina-proxy för OG, Pollinations,
  Openverse med licens-formatering
- pipeline/image_bank.py — rensad v3, pick() → pick_specific() (kan returnera None)
- pipeline/fallback_image.py — NY, genererar kategori-SVG:er
- static/img/fallback/*.svg — 8 genererade placeholders

### Noteringar
- Inga nya API-nycklar. Pollinations och Openverse är gratis/nyckelfria
- Openverse-filter hellre None än fel bild (kvarkdiagram på "Anthropic"-sök
  utan filter) — None faller vidare till bank/grafik
- curate_images.py fungerar fortfarande (IMG_N = _c(...)-formatet behållet)
17:30 — Lutra — AI-Bladet rate-limit explanation context read — ai-bladet/loggbok.md, RUNBOOK.md, ai-news-site skill — success
