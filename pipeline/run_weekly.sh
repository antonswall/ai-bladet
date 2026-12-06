#!/bin/bash
# AI-Bladet — Weekly runner
# Körs av cron varje söndag. Auto-deployar vid godkänd validering.

set -euo pipefail

# Robust PATH — cron startar med minimal miljö. Säkerställ homebrew (node/python3),
# system-bin och Hermes-venv så att inget steg kraschar tyst på saknad binär.
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$HOME/ai-bladet/pipeline/.venv/bin:$HOME/.hermes/hermes-agent/venv/bin:$PATH"

KEEP_DISTRIBUTION=0
if [ "${2:-}" = "--keep-distribution" ]; then
    if [ "${1:-}" != "--resume-from-validation" ]; then
        echo "❌ --keep-distribution kräver --resume-from-validation"
        exit 1
    fi
    KEEP_DISTRIBUTION=1
fi

PROJECT_DIR="$HOME/ai-bladet"
PIPELINE_DIR="$PROJECT_DIR/pipeline"
mkdir -p "$PROJECT_DIR/pipeline/output"
LOG_FILE="$PROJECT_DIR/pipeline/output/runner-$(date +%Y-%m-%d_%H%M).log"

exec > >(tee -a "$LOG_FILE") 2>&1

echo "══════════════════════════════════════"
echo "  AI-BLADET · Weekly Runner"
echo "  $(date '+%Y-%m-%d %H:%M')"
echo "══════════════════════════════════════"

# ── Steg 1: Pipeline ──────────────────────────────────────
echo ""
echo "📡 Pipeline startar..."

cd "$PIPELINE_DIR"

# Source env
openrouter_override=${AI_BLADET_ALLOW_OPENROUTER-}
if [ -f "$HOME/.hermes/.env" ]; then
    export $(grep -v '^#' "$HOME/.hermes/.env" | xargs)
fi
if [ -f "$PROJECT_DIR/.env" ]; then
    export $(grep -v '^#' "$PROJECT_DIR/.env" | xargs)
fi
if [ -n "$openrouter_override" ]; then
    export AI_BLADET_ALLOW_OPENROUTER="$openrouter_override"
fi

# ── Preflight: faila TIDIGT och TYDLIGT (till Telegram) om miljön saknar något ──
preflight_fail=0
for bin in python node git claude; do
    command -v "$bin" >/dev/null 2>&1 || { echo "❌ PREFLIGHT: '$bin' saknas i PATH"; preflight_fail=1; }
done
# Hela dep-setet som pipelinen importerar (collect→write). Missade feedparser
# i v1 → torrkörningen 2026-06-18 kraschade i collect.py i stället för i preflight.
python -c "import requests, bs4, lxml, feedparser, trafilatura, yaml" 2>/dev/null \
    || { echo "❌ PREFLIGHT: python-deps saknas (kräver requests/bs4/lxml/feedparser/trafilatura/yaml) i $(command -v python || echo python)"; preflight_fail=1; }
if [ -z "${OPENROUTER_API_KEY:-}" ]; then
    echo "ℹ️  PREFLIGHT: OPENROUTER_API_KEY saknas — använder sessionslös Claude CLI"
fi
if [ -z "${SKIP_GIT_PUSH:-}" ]; then
    git -C "$PROJECT_DIR" var GIT_AUTHOR_IDENT >/dev/null 2>&1 \
        || { echo "❌ PREFLIGHT: Git-identitet saknas — konfigurera user.name och user.email i repot"; preflight_fail=1; }
    git_preflight_ok=0
    for git_attempt in 1 2 3; do
        if git_output=$(GIT_TERMINAL_PROMPT=0 git -C "$PROJECT_DIR" -c credential.interactive=false \
            push --dry-run origin HEAD:refs/heads/main 2>&1); then
            printf '%s\n' "$git_output"
            git_preflight_ok=1
            break
        fi
        printf '%s\n' "$git_output"
        case "$git_output" in
            *"Failed to connect"*|*"Could not resolve host"*|*"Couldn't connect"*|*"Connection timed out"*|*"Connection reset"*|*"Operation timed out"*|*"error: 502"*|*"error: 503"*|*"error: 504"*)
                if [ "$git_attempt" -lt 3 ]; then
                    echo "⚠️ PREFLIGHT: tillfälligt nätverksfel mot GitHub — nytt försök $((git_attempt + 1))/3"
                    sleep $((git_attempt * 15))
                    continue
                fi
                echo "❌ PREFLIGHT: GitHub kan inte nås — nätverksfel efter 3 försök"
                ;;
            *) echo "❌ PREFLIGHT: Git-push saknar fungerande autentisering eller skrivåtkomst" ;;
        esac
        break
    done
    if [ "$git_preflight_ok" -ne 1 ]; then
        preflight_fail=1
    fi
fi
if [ "$preflight_fail" -ne 0 ]; then
    echo "⛔ Avbryter FÖRE pipeline — åtgärda ovan. Inget skrivet, inget pushat, inget halvgjort."
    exit 1
fi
# Gör inget betalt/live LLM-smoke här. Första riktiga anropet har egen tydlig
# felhantering och fallback; ett smoke per veckokörning vore ren usage-overhead.
echo "✅ Preflight OK — python=$(command -v python), node $(node -v), claude=$(claude --version)"
if [ "${1:-}" = "--preflight-only" ]; then
    echo "PREFLIGHT_ONLY — inget innehåll genererat eller publicerat"
    exit 0
fi

# Återanvänd checkpoint från samma vecka. Collect kan ha lyckats även om
# ett senare steg eller cronens timeout stoppade körningen.
WEEK_STEM=$(python -c "from datetime import date; y,w,_=date.today().isocalendar(); print(f'{y}-{w:02d}')")
CANDIDATE_FILE="$PIPELINE_DIR/output/candidates/$WEEK_STEM.json"
RESEARCH_FILE="$PIPELINE_DIR/output/images/$WEEK_STEM.json"
ISSUE_FILE="$PROJECT_DIR/content/$WEEK_STEM.md"
WEEK="$PIPELINE_DIR/output/validated/$WEEK_STEM.json"
CANDIDATE_COUNT=0
if [ -f "$CANDIDATE_FILE" ]; then
    CANDIDATE_COUNT=$(python -c "import json; print(len(json.load(open('$CANDIDATE_FILE')).get('candidates', [])))" 2>/dev/null || echo 0)
fi
if [ "${1:-}" = "--resume-from-write" ] || [ "${1:-}" = "--resume-from-validation" ]; then
    if [ "$CANDIDATE_COUNT" -eq 0 ] || [ ! -s "$RESEARCH_FILE" ]; then
        echo "❌ Återupptagning kräver sparade kandidater och research för $WEEK_STEM"
        exit 1
    fi
    echo "♻️  Återupptar $WEEK_STEM från $RESEARCH_FILE"
else
    if [ "$CANDIDATE_COUNT" -gt 0 ]; then
        echo "♻️  Återupptar från sparade kandidater: $CANDIDATE_FILE ($CANDIDATE_COUNT st)"
    else
        python collect.py || { echo "❌ collect failade"; exit 1; }
    fi
    python dedup.py || { echo "❌ dedup failade"; exit 1; }
    python score.py || { echo "❌ score failade"; exit 1; }
    python research.py --limit 15 || { echo "❌ research failade"; exit 1; }
    python images.py || { echo "❌ images failade"; exit 1; }
fi
MAX_RETRIES=3
if [ "${1:-}" = "--resume-from-validation" ]; then
    if [ ! -s "$ISSUE_FILE" ]; then
        echo "❌ Återupptagning från validering kräver $ISSUE_FILE"
        exit 1
    fi
    MAX_RETRIES=1
else
    python write.py "$RESEARCH_FILE" --output "$ISSUE_FILE" || { echo "❌ write failade"; exit 1; }
fi

echo "✅ Pipeline klar"

# ── Steg 2: Validering + Retry-loop ──────────────────────────
echo ""
echo "🔍 Validerar (max $MAX_RETRIES försök)..."

ATTEMPT=0
VALIDATE_EXIT=1

while [ "$ATTEMPT" -lt "$MAX_RETRIES" ]; do
    ATTEMPT=$((ATTEMPT + 1))
    echo ""
    echo "  ── Försök $ATTEMPT/$MAX_RETRIES ──"

    if python validate.py --content "$ISSUE_FILE" --research "$RESEARCH_FILE"; then
        VALIDATE_EXIT=0
    else
        VALIDATE_EXIT=$?
    fi

    # Hämta resultat
    if [ -f "$WEEK" ]; then
        WEEK_NUM=$(python3 -c "import json; d=json.load(open('$WEEK')); print(d['frontmatter'].get('week','?'))" 2>/dev/null || echo "?")
        PASS_RATE=$(python3 -c "import json; d=json.load(open('$WEEK')); print(f\"{d['meta']['pass_rate']*100:.0f}%\")" 2>/dev/null || echo "?")
        ISSUE_COUNT=$(python3 -c "import json; d=json.load(open('$WEEK')); print(d['meta']['issue_count'])" 2>/dev/null || echo "?")

        # Kolla hårda checks
        DUP_FAIL=$(python3 -c "import json; d=json.load(open('$WEEK')); print('FAIL' if d.get('validation',{}).get('duplication',{}).get('duplicate') else '')" 2>/dev/null)
        SE_FAIL=$(python3 -c "import json; d=json.load(open('$WEEK')); print('FAIL' if not d.get('validation',{}).get('se_eu_angle',{}).get('found') else '')" 2>/dev/null)
    else
        PASS_RATE="?"
        ISSUE_COUNT="?"
        DUP_FAIL=""
        SE_FAIL=""
    fi

    if [ "$VALIDATE_EXIT" -eq 0 ]; then
        echo "✅ Validering PASS ($PASS_RATE, $ISSUE_COUNT issues)"
        break
    fi

    # FAIL — bygg feedback för retry
    echo "❌ Validering FAIL ($PASS_RATE, $ISSUE_COUNT issues) — försök $ATTEMPT/$MAX_RETRIES"

    FEEDBACK=""
    if [ -f "$WEEK" ]; then
        FEEDBACK=$(python3 -c "
import json
d=json.load(open('$WEEK'))
issues = d.get('validation',{}).get('issues',[])
dup = d.get('validation',{}).get('duplication',{})

lines = []
if dup.get('duplicate'):
    lines.append(f'DUBBLETT: {dup.get(\"reason\",\"\")}')

editorial = d.get('validation',{}).get('news_editorial',{})
if not editorial.get('ok', True):
    lines.append('NYHETSURVAL: ' + editorial.get('reason', ''))

# Lägg till SE/EU fail
if not d.get('validation',{}).get('se_eu_angle',{}).get('found'):
    lines.append('SE/EU-VINKEL SAKNAS: Minst en story måste ha svensk eller EU-vinkel.')

# Konsekvensrad saknas (regel 19)
k = d.get('validation',{}).get('konsekvensrad',{})
if k and not k.get('ok', True):
    lines.append('KONSEKVENSRAD SAKNAS: ' + '; '.join(k.get('missing', [])) + ' — lägg till raden, eller ta bort notisen helt om den inte är en riktig nyhet (skriv aldrig meta-notiser om att ett segment utelämnas).')

for story in d.get('validation',{}).get('word_counts',{}).get('stories',[]):
    if not story.get('ok', True):
        lines.append(f'FÖR KORT: {story.get(\"headline\",\"?\")} har {story.get(\"words\",0)} ord; minst {story.get(\"min\",150)} krävs i body. Utöka med belagda fakta ur research, inte utfyllnad.')

for severity in ('high', 'medium', 'low'):
    for i in issues:
        if i.get('severity') == severity and i.get('supported') is not True:
            lines.append(f'[{severity.upper()}] {i.get(\"location\",\"?\")}: {i.get(\"claim\",\"\")}\n  Problem: {i.get(\"problem\",\"\")}')

if issues:
    lines.append('Stryk påståenden utan stöd i den egna briefen. Byt ut artikeln om själva nyheten saknar stöd.')
print(chr(10).join(lines))
" 2>/dev/null)
    else
        FEEDBACK="Validering returnerade inget resultat. Kontrollera pipeline-output."
    fi

    if [ -z "$FEEDBACK" ]; then
        FEEDBACK="Valideringsfel utan specifika issues. Kör om med striktare källkoll."
    fi

    # Retry med feedback
    if [ "$ATTEMPT" -lt "$MAX_RETRIES" ]; then
        echo ""
        echo "  🔄 Retry: skickar feedback till Sonnet..."
        python write.py "$RESEARCH_FILE" --output "$ISSUE_FILE" --feedback "$FEEDBACK" \
            || { echo "❌ write.py failade under retry"; break; }
    fi
done

# ── Steg 3: Beslut ────────────────────────────────────────
if [ "$VALIDATE_EXIT" -eq 0 ]; then
    echo ""
    echo "✅ Validering GODKÄND efter $ATTEMPT försök"

    # Bygg site
    echo ""
    echo "🔨 Bygger site..."
    cd "$PROJECT_DIR"
    node build.js || { echo "❌ build failade"; exit 1; }

    if [ -z "${SKIP_GIT_PUSH:-}" ]; then
        echo ""
        echo "📤 Pushar till GitHub..."
        git add -A
        if ! git diff --cached --quiet; then
            git commit -m "Vecka ${WEEK_NUM:-$(date +%W)} · $(date +%Y-%m-%d) — auto" \
                || { echo "❌ git commit failade — ingen push"; exit 1; }
        fi
        git push origin main || { echo "❌ git push failade"; exit 1; }

        if [ "$KEEP_DISTRIBUTION" -eq 1 ]; then
            python "$PIPELINE_DIR/verify_deploy.py" --issue "$ISSUE_FILE" --require-assets \
                || { echo "❌ Rättelsen kunde inte verifieras live"; exit 1; }
            echo "🚀 Rättelse deployad till ai-bladet.pages.dev med befintlig distribution"
            exit 0
        fi

        ISSUE_FILE="$PROJECT_DIR/content/$WEEK_STEM.md"
        python "$PIPELINE_DIR/verify_deploy.py" --issue "$ISSUE_FILE" \
            || { echo "❌ Content-pushen kunde inte verifieras live — stoppar före SeenDB och distribution"; exit 1; }

        # Sajten är nu publicerad. Lås därför veckans kandidater i SeenDB direkt:
        # externa distributionsfel får aldrig göra redan publicerade nyheter "nya"
        # igen nästa vecka (vecka 34→35 återanvände annars samma Grok-lead).
        python "$PIPELINE_DIR/collect.py" --commit-seen "$CANDIDATE_FILE" \
            || { echo "❌ SeenDB-commit misslyckades efter sajtpublicering"; exit 1; }

        # Moltbook: avkopplad 2026-09-01 (spamfilter blockerade alla poster, inget appeal-API).
        MOLTBOOK_STATUS=0

        # Distribution — generera audio, X-content, etc.
        echo ""
        echo "📢 Distribuerar veckans nummer..."
        if [ -f "$ISSUE_FILE" ]; then
            # `python` = venv-tolken som preflight validerar. `python3` pekar på
            # homebrew 3.14 utan requests/yaml och med trasig pyexpat, och
            # distribute.py startar sina moduler med sys.executable — hela
            # distributionen dog alltså på fel tolk.
            python "$PIPELINE_DIR/distribute.py" --issue "$ISSUE_FILE" \
                || { echo "❌ Distribution misslyckades — stoppar före slutpush och SeenDB-commit"; exit 1; }
            # Bygg om sajten med nya assets (audio etc.)
            cd "$PROJECT_DIR"
            node build.js || { echo "❌ Re-build efter distribution misslyckades"; exit 1; }
            git add -A
            if ! git diff --cached --quiet; then
                git commit -m "distribute: vecka ${WEEK_NUM:-$(date +%W)} · $(date +%Y-%m-%d)" \
                    || { echo "❌ Distribution commit misslyckades — ingen push"; exit 1; }
            fi
            git push origin main || { echo "❌ Distribution push misslyckades"; exit 1; }
            python "$PIPELINE_DIR/verify_deploy.py" --issue "$ISSUE_FILE" --require-assets \
                || { echo "❌ Slutpushen kunde inte verifieras live"; exit 1; }
        else
            echo "❌ Ingen issue-fil hittad för distribution: $ISSUE_FILE"
            exit 1
        fi

        echo ""
        echo "══════════════════════════════════════"
        echo "  🚀 DEPLOYAD till ai-bladet.pages.dev"
        if [ "$MOLTBOOK_STATUS" -ne 0 ]; then
            echo "  ❌ Moltbook: EJ synligt publicerad (exit $MOLTBOOK_STATUS)"
            echo "     Sajt, feeds och distribution är klara — bara Moltbook återstår."
        fi
    else
        echo ""
        echo "══════════════════════════════════════"
        echo "  ✅ TESTKÖRNING — ingen push (SKIP_GIT_PUSH satt)"
    fi
    echo "  Vecka: ${WEEK_NUM:-$(date +%W)}"
    echo "  Validering: $PASS_RATE pass-rate"
    echo "  Issues: $ISSUE_COUNT"
    echo "  Försök: $ATTEMPT"
    echo "══════════════════════════════════════"
    if [ "${MOLTBOOK_STATUS:-0}" -ne 0 ]; then
        exit 1
    fi

else
    echo ""
    echo "══════════════════════════════════════"
    echo "  ⛔ INGEN DEPLOY — validering underkänd efter $MAX_RETRIES försök"
    echo "  Vecka: ${WEEK_NUM:-$(date +%W)}"
    echo "  Pass-rate: $PASS_RATE (tröskel: 70%)"
    echo "  Issues: $ISSUE_COUNT"
    echo ""
    echo "  📄 Full rapport: pipeline/output/validated/"
    echo "  📄 Utkast: content/${WEEK_STEM:-vecka-okänd}.md"
    echo "══════════════════════════════════════"

    exit 1
fi
