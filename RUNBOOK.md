# AI-Bladet — Driftrunbook

Operativ manual för den autonoma söndagskörningen. Vad som händer automatiskt,
vad du gör när något går fel, och hur du kör manuellt.

## Hur det är kopplat

- **Schemaläggning:** Hermes-agenten *lutra* (INTE system-cron/GitHub Actions).
  Jobb "AI-Bladet söndag", `0 7 * * 0` (söndagar 07:00), `deliver=telegram`.
  Konfig: `~/.hermes/cron/jobs.json`. **Anton ändrar cron själv via lutra.**
- **Runner:** `pipeline/run_weekly.sh` (källa, versionshanterad). Hermes kör wrappern
  `~/.hermes/scripts/ai-bladet-weekly.sh`, som gör `exec` av repo-skriptet.
  Hermes blockerar symlänkar som pekar utanför scripts-katalogen; använd därför
  **inte** symlänk här.
- **Timeout:** `cron.script_timeout_seconds: 1800` i `~/.hermes/config.yaml`.
- **Modeller/kostnad:** Claude CLI via befintligt abonnemang (Haiku; Sonnet för skrivning). OpenRouter är avstängt som standard, även om nyckel finns. `AI_BLADET_ALLOW_OPENROUTER=1` får bara sättas efter Antons uttryckliga opt-in. Lokal svensk TTS används när ElevenLabs-nyckel saknas.
- **Flöde:** preflight (Python-deps + Git-identitet och push dry-run; inga LLM-smokes) → checkpoint/collect → dedup → score →
  research → images → write → validering (max 3 fungerande feedback-retries) →
  build → git push → live-verifiering → SeenDB-commit → distribution → slut-push →
  live-verifiering av sida + feeds + assets → Cloudflare Pages på https://ai-bladet.pages.dev/
- **Feltolerans:** enstaka källfel tillåts om minst 75 % av källorna och minst 50
  nya kandidater återstår. Kandidater markeras inte som sedda förrän hela
  publiceringen lyckats. En omkörning samma vecka återupptar sparad kandidatfil.
- **Loggar:** `pipeline/output/runner-ÅÅÅÅ-MM-DD_HHMM.log` + leverans till Telegram.

## Manuell körning

```bash
# Torrkörning — kör allt UTOM git push (bygger lokalt, deployar inte):
SKIP_GIT_PUSH=1 bash ~/ai-bladet/pipeline/run_weekly.sh

# Skarp körning (samma som cron gör):
bash ~/ai-bladet/pipeline/run_weekly.sh

# Om veckans insamling, research och bilder är klara: skriv om och validera,
# publicera sedan som vanligt vid PASS.
AI_BLADET_ALLOW_OPENROUTER=0 bash ~/ai-bladet/pipeline/run_weekly.sh --resume-from-write
```
⚠️ Skriver över `content/ÅÅÅÅ-VV.md` för innevarande vecka (write.py regenererar).
Vill du behålla en handtrimmad utgåva: ta en kopia först.

För en rättelse av redan publicerad utgåva där ljud, meme och övrig distribution
ska återanvändas, kör validering, bygge, push och livekontroll med:

```bash
AI_BLADET_ALLOW_OPENROUTER=0 bash ~/ai-bladet/pipeline/run_weekly.sh --resume-from-validation --keep-distribution
```

## Fel-lägen & åtgärder

### 1. Validering underkänd efter 3 försök
- **Vad händer:** INGEN deploy. Utkastet ligger kvar i `content/ÅÅÅÅ-VV.md`.
  Rapport till Telegram + `pipeline/output/validated/`.
- **Du gör:** läs senaste filen i `pipeline/output/validated/` (fält `validation.issues`,
  `pass_rate`). Rätta `content/-filen` för hand, eller kör om. Vanliga orsaker:
  hallucinerad siffra/citat, saknad SE/EU-vinkel, dubblett lead↔sektion.
- **Validera det redigerade utkastet för innevarande ISO-vecka och publicera vid PASS:**
  ```bash
  AI_BLADET_ALLOW_OPENROUTER=0 bash ~/ai-bladet/pipeline/run_weekly.sh --resume-from-validation
  ```

### 2. Claude/Sonnet (OpenRouter) nere
- **Symptom:** `write.py` loggar "OpenRouter/Sonnet error" / tomt svar → steget failar.
- **Du gör:** oftast övergående. Kör om senare samma dag (`bash run_weekly.sh`).
  Kvarstår det: kolla OpenRouter-status + saldo. Inget halvpublicerat — failar före build.

### 3. git commit/push failar (identitet, nät eller auth)
- **Vad händer:** build och utgåvan är bevarade. Vid commit-fel är innehållet staged men inte committat; runnern stoppar före push. Vid enbart push-fel finns commiten lokalt.
- Saknas identitet: återställ `user.name` och `user.email` repo-lokalt från verifierad commithistorik. Saknas GitHub-auth: `gh auth login --hostname github.com --git-protocol https --web`, sedan `gh auth setup-git` och icke-interaktiv push dry-run. Lämna inga tokens i chatten.
- **Du gör:** när nät/auth är tillbaka:
  ```bash
  cd ~/ai-bladet && git push origin main
  ```
  Cloudflare deployar på push. Auth = osxkeychain (datorn måste vara upplåst).

### 4. Preflight-stopp ("❌ PREFLIGHT: …")
- GitHub-nätverksfel får högst tre försök (15/30 sekunders väntan); permanent nätfel märks som nätverksfel, inte auth. Auth-/skrivåtkomstfel återförsöks inte.
- Saknad binär/dep/nyckel. Avbryter FÖRE pipeline (inget halvgjort). Åtgärda det
  som listas (t.ex. `pip install requests beautifulsoup4 lxml`, eller nyckel i
  `~/.hermes/.env`) och kör om.

### 5. Inget hände alls på söndag
- Datorn (Mac Mini) måste vara på + upplåst kl 07:00. Kolla lutra-jobbets
  `last_run_at`/`last_status` i `~/.hermes/cron/jobs.json` och Telegram-leveransen.

### 6. Push lyckades men rätt upplaga syns inte live
- `pipeline/verify_deploy.py` väntar automatiskt på Cloudflare och försöker upp till
  18 gånger med 10 sekunders mellanrum.
- Första gaten kräver rätt utgåvetitel på både startsidan och veckans permalink innan
  SeenDB eller distribution får fortsätta.
- Slutgaten kräver dessutom aktuell RSS, podcast-RSS, MP3 och meme-PNG.
- Runnern får inte skriva `DEPLOYAD` om någon live-kontroll saknas. Exakt URL/fel syns
  i runnerloggen och levereras till Telegram.

### 7. ElevenLabs-nyckel saknas vid distribution
- `distribute_audio.py` använder då automatiskt macOS-rösten Alva via `say`, och ffmpeg för MP3. Ingen extern tjänst eller API-kostnad för denna reservväg.
- Kräver svensk Alva-röst (`say -v '?'`), samt ffmpeg i PATH eller `~/.hermes/tools/ffmpeg-*-darwin-*/ffmpeg`.
- Återuppta bara ljudsteget, bevara befintligt manus/MP3 och kontrollera MP3-avkodning före build/push. Podcastfeedens enclosure ska matcha faktisk filstorlek.
- Om lokal TTS saknar beroenden eller failar: explicit fel, ingen falsk ljudframgång. Lösenord/API-nycklar ska aldrig lämnas i chatten.

## Manuell innehållsgranskning (rekommenderat)
Sajten deployar utan mänsklig granskning. Kolla `ai-bladet.pages.dev` söndag fm:
rubriker, bild/rubrik-matchning, att inga konstiga siffror smugit sig in. Hittar du
fel → rätta `content/-filen` → `node build.js` → commit/push (se §1).
