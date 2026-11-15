#!/usr/bin/env python3
"""
AI-Bladet — Scoring & Filtrering (Pipeline Steg 3)
====================================================
DeepSeek V4 Pro bedömer och rangordnar dedupade kandidater.

Två steg:
1. Pre-filter (mekanisk) — sålla bort uppenbart irrelevant
2. AI-scoring (DeepSeek V4 Pro) — bedöm nyhetsvärde, lead-potential, kategori

Input:  output/deduped/{YYYY-WW}.json
Output: output/scored/{YYYY-WW}.json
"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests

from llm import llm_call

# ─── Config ───────────────────────────────────────────────────────────────────

PIPELINE_DIR = Path(__file__).parent
INPUT_DIR = PIPELINE_DIR / "output" / "deduped"
OUTPUT_DIR = PIPELINE_DIR / "output" / "scored"
BATCH_SIZE = 25  # kandidater per API-anrop

# Temporal decay — nyare nyheter får högre score
# inspiration från promptdeep på Moltbook 🦞
TEMPORAL_DECAY_PER_DAY = 0.85  # ~0.72 efter 2 dagar, ~0.32 efter 7 dagar

# Första omslaget ska i första hand hitta faktiska modellsläpp. Dessa signaler
# används före LLM-scoring för att modellreleaser inte ska falla bort i topp-100.
MODEL_RELEASE_TERMS = (
    "release", "released", "launch", "launched", "introducing", "introduces",
    "available", "public preview", "public beta", "weights", "model update",
    "lanserar", "lansering", "släpper", "släpp", "tillgänglig",
)
MODEL_FAMILY_TERMS = (
    "gpt", "chatgpt", "claude", "gemini", "deepseek", "llama", "qwen",
    "mistral", "grok", "command", "phi", "nemotron", "gemma", "yi",
    "kimi", "minimax", "hunyuan",
)
MODEL_RELEASE_BONUS = 2

# Editorial fatigue — samma leverantör får inte äga leaden vecka efter vecka.
# Om en entity varit lead minst två av de senaste fyra numren får nya kandidater
# från samma entity en tydlig score-sänkning. Detta fångar t.ex. Grok/xAI-spåret.
RECENT_LEAD_WINDOW = 4
RECENT_LEAD_REPEAT_THRESHOLD = 2
RECENT_LEAD_FATIGUE_PENALTY = 12

# ─── Kända labb-organisationer på HF ─────────────────────────────────────────

KNOWN_HF_ORGS = [
    "meta", "openai", "google", "microsoft", "anthropic", "nvidia", "intel",
    "deepseek", "mistralai", "qwen", "Qwen", "QwenLM",
    "stabilityai", "black-forest-labs", "cohere",
    "01-ai", "THUDM", "zhipuai", "moonshotai", "ByteDance", "MiniMax",
    "allenai", "internlm", "OpenBMB",
    "huggingface", "facebook", "facebookresearch",
    "apple", "ibm", "samsung",
    "upstage", "kakaobrain", "naver",
]

# ─── Pre-filter ───────────────────────────────────────────────────────────────

# Konkreta verktygs-/release-signaler — små aktörer med riktiga släpp ska INTE
# filtreras bort. Ett verktyg från en okänd org kan vara veckans lead.
_VERKTYG_KEYWORDS = [
    "release", "released", "launch", "open source", "open-source",
    "verktyg", "tool", "cli", "sdk", "api", "agent", "plugin",
    "gguf", "instruct", "quantized", "fine-tune", "finetune",
    "v1.", "v2.", "v3.", "1.0", "2.0", "weights",
]


def _ar_verktygssignal(text: str) -> bool:
    """Signalerar texten ett konkret verktyg/modellsläpp?"""
    return any(kw in text for kw in _VERKTYG_KEYWORDS)


def _ar_modellrelease_signal(candidate: dict) -> bool:
    """Mekanisk upptäckt av möjliga modellsläpp inför AI-scoring."""
    text = f"{candidate.get('title', '')} {candidate.get('summary', '')}".lower()
    has_model = any(term in text for term in MODEL_FAMILY_TERMS)
    has_release = any(term in text for term in MODEL_RELEASE_TERMS)
    return has_model and has_release


def prioritize_scoring_candidates(candidates: list[dict], limit: int = 100) -> list[dict]:
    """Reservera plats för samhällsbevakning utan att garantera publicering."""
    if limit <= 0:
        return []
    terms = ("safety", "alignment", "unauthorized", "risk", "ethic", "regulation",
             "policy", "legislation", "agi", "säkerhet", "etik", "politik",
             "reglering", "delayed", "paused", "cancelled", "inställt", "försen")
    public_interest = [c for c in candidates if any(
        term in f"{c.get('title', '')} {c.get('summary', '')}".lower()
        for term in terms)]
    reserved = public_interest[:max(1, limit // 5)]
    selected_ids = {id(c) for c in reserved}
    remaining = [c for c in candidates if id(c) not in selected_ids]
    releases = [c for c in remaining if _ar_modellrelease_signal(c)]
    others = [c for c in remaining if not _ar_modellrelease_signal(c)]
    return (reserved + releases + others)[:limit]


def pre_filter(candidates: list[dict]) -> list[dict]:
    """Ta bort uppenbart irrelevanta kandidater mekaniskt."""
    kept = []
    removed = 0
    reasons = []

    for c in candidates:
        sid = c.get("source_id", "")
        title = c.get("title", "")
        summary = c.get("summary", "")
        text = f"{title} {summary}".lower()

        # HF Models: behåll kända orgs, tillräckliga downloads ELLER konkret
        # release-signal — små aktörer med riktiga verktygssläpp ska med.
        if sid == "hf-models":
            org_match = any(org.lower() in text for org in KNOWN_HF_ORGS)
            # Kolla downloads i summary
            dl_match = re.search(r"Downloads:\s*([\d,]+)", summary)
            downloads = 0
            if dl_match:
                downloads = int(dl_match.group(1).replace(",", ""))

            if not org_match and downloads < 1000 and not _ar_verktygssignal(text):
                removed += 1
                reasons.append(f"HF Models (okänd org, {downloads} dl): {title[:60]}")
                continue

        # arXiv papers utan upvotes
        if sid in ("arxiv-cs-ai", "arxiv-cs-cl", "arxiv-cs-lg", "arxiv-cs-cv", "arxiv-stat-ml"):
            # Behåll om den även finns i HF Daily Papers (har upvotes) eller nämner kända saker
            known_keywords = ["gpt", "llm", "transformer", "diffusion", "rlhf", "rag",
                              "agent", "alignment", "safety", "benchmark",
                              "openai", "anthropic", "google", "deepmind", "gemini", "meta",
                              "fine-tuning", "pretraining", "attention"]
            if not any(kw in text for kw in known_keywords):
                removed += 1
                reasons.append(f"arXiv (ingen relevant keyword): {title[:60]}")
                continue

        # Duplicerade Google News-titlar
        if sid in ("google-news-ai", "google-news-sv"):
            title_lower = title.lower()
            # Kolla om titeln är för vag (bara företagsnamn)
            if len(title) < 30 and not any(kw in title_lower for kw in ["ai", "model", "release", "launch"]):
                removed += 1
                reasons.append(f"Google News (för vag): {title[:60]}")
                continue

        kept.append(c)

    if removed > 0:
        print(f"  🗑️  Pre-filter: {removed} borttagna")
        for r in reasons[:5]:
            print(f"    → {r}")

    return kept


# ─── AI-scoring (DeepSeek V4 Pro) ─────────────────────────────────────────────

SCORE_SYSTEM_PROMPT = """Du är en AI-nyhetsredaktör. Din uppgift: bedöm och poängsätt AI-nyheter inför ett svenskt veckobrev.

Målgruppen är personer som BYGGER med AI dagligen — utvecklare, produktfolk, AI-entusiaster.

Varje artikel får en score baserat på:
- Nyhetsvärde (1-10): Hur viktig är nyheten för AI-branschen?
- Lead-potential (1-5): Skulle detta kunna vara veckans lead story?
- Aktionabilitet (ja/nej): Skulle en person som bygger med AI dagligen ändra något
  i sitt arbete DEN HÄR VECKAN på grund av den här nyheten? Ja → hög lead-potential.
  Aktionabilitet är information, inte ett villkor för huvudnyhet.
  Säkerhet, etik, politik och forskning bedöms efter betydelse och evidens,
  på samma villkor som verktyg och modellsläpp.
- Svensk relevans (0-3): Relevant för svenska läsare? (Svenska bolag, EU-policy, svenska forskare)
- Kategori: Modeller, Politik, Verktyg, Forskning, Företag, Säkerhet, Övrigt

Extra prioritet för första omslaget:
- Sätt model_release=true endast när artikeln beskriver ett konkret modellsläpp,
  preview, beta eller tydligt tillgänglig modelluppdatering.
- Sätt model_release=false för rykten, benchmarkartiklar, finansiering och allmänna
  modellnyheter utan ett faktiskt släpp.
- Sätt release_status till released, preview, beta, announced, rumor eller none.
- Ett verifierat större modellsläpp ska normalt få lead_potential 4-5 och kategorin Modeller.

Lead-potential ska spegla nyhetsvärde, samhällskonsekvenser och evidens.
Betydande säkerhetsincidenter, politiska beslut och stoppade släpp kan få 4-5
även utan omedelbar nytta för utvecklare. Optimism utan glorifiering:
beakta risker, makt, ansvar och dokumenterade AGI-relevanta förmågeskiften.
Ett påstående om AGI är inte belagt bara för att en leverantör säger det.

Din bedömning påverkar direkt vilka nyheter som publiceras. Var noggrann och motivera kort."""


def build_scoring_prompt(batch: list[dict], start_idx: int) -> str:
    """Bygg en prompt för en batch kandidater."""
    items = []
    for i, c in enumerate(batch):
        idx = start_idx + i
        items.append(
            f"[{idx}] Källa: {c.get('source_label', '?')}\n"
            f"    Titel: {c.get('title', '')}\n"
            f"    Sammanfattning: {c.get('summary', 'Ingen')[:200]}\n"
        )

    prompt = f"""Poängsätt följande AI-nyheter (lista med {len(batch)} st):

{"".join(items)}
Svara endast med JSON-format, ingen annan text:

{{
  "scores": [
    {{
      "id": 0,
      "news_value": 1-10,
      "lead_potential": 1-5,
      "actionable": true/false,
      "swedish_relevance": 0-3,
      "category": "Modeller|Politik|Verktyg|Forskning|Företag|Säkerhet|Övrigt",
      "model_release": true/false,
      "release_status": "released|preview|beta|announced|rumor|none",
      "reason": "kort motivering (max 15 ord)"
    }}
  ]
}}

Varje objekt i listan 'scores' har 'id' som matchar artikelns index inom denna batch ({start_idx}-{start_idx + len(batch) - 1}).
Var strikt — ge inte höga poäng i onödan. En 7:a i nyhetsvärde är en riktigt stor nyhet."""

    return prompt


def parse_scores(response: str, batch: list[dict], start_idx: int) -> list[dict]:
    """Parsa LLM-svar (kan vara markdown-omslaget JSON) till scores per kandidat."""
    try:
        # Strippa eventuellt ```json ... ``` markdown-block från Claude/etc
        stripped = re.sub(r"^```(?:json)?\s*", "", response.strip(), flags=re.IGNORECASE)
        stripped = re.sub(r"\s*```$", "", stripped.strip())
        # Ta bort trailing kommatecken före } eller ] (vanlig LLM-bugg)
        stripped = re.sub(r",\s*([}\]])", r"\1", stripped)
        response = stripped
        # Hitta JSON i svaret
        json_match = re.search(r"\{.*\}", response, re.DOTALL)
        if not json_match:
            print(f"  ⚠️  Ingen JSON i svar: {response[:200]}", file=sys.stderr)
            return _default_scores(batch, start_idx)

        data = json.loads(json_match.group(0))
        scores = data.get("scores", [])
        if len(scores) < len(batch):
            print(
                f"  ⚠️  Ofullständigt scoresvar: {len(scores)}/{len(batch)}",
                file=sys.stderr,
            )
            return _default_scores(batch, start_idx)
        by_id = {s["id"]: s for s in scores}

        results = []
        for i, c in enumerate(batch):
            idx = start_idx + i
            s = by_id.get(idx, by_id.get(i, {}))
            results.append({
                "score": _clamp(s.get("news_value", 5), 1, 10),
                "lead_potential": _clamp(s.get("lead_potential", 3), 1, 5),
                "actionable": bool(s.get("actionable", False)),
                "swedish_relevance": _clamp(s.get("swedish_relevance", 0), 0, 3),
                "category": s.get("category", "Övrigt"),
                "model_release": bool(s.get("model_release", False)),
                "release_status": s.get("release_status", "none"),
                "reason": s.get("reason", ""),
            })
        return results

    except (json.JSONDecodeError, AttributeError) as e:
        print(f"  ⚠️  JSON-parsefel: {e}", file=sys.stderr)
        return _default_scores(batch, start_idx)


def _clamp(val, lo, hi):
    try:
        return max(lo, min(hi, int(val)))
    except (TypeError, ValueError):
        return lo


def _default_scores(batch: list[dict], start_idx: int) -> list[dict]:
    """Default scores om API-anropet misslyckas."""
    return [
        {"score": 5, "lead_potential": 3, "actionable": False, "swedish_relevance": 0, "category": "Övrigt", "model_release": False, "release_status": "none", "reason": "API-fallback"}
        for _ in batch
    ]


# ─── Slutgiltig scoring (viktad) ──────────────────────────────────────────────


# Nyhetsvärde går före kategori.
KATEGORI_BONUS = {}


def _apply_pinned(candidates: list[dict], week: str) -> list[dict]:
    """Lägg redaktionellt prioriterade nyheter (config/pinned.yaml) först."""
    try:
        import yaml
        with open(PIPELINE_DIR / "config" / "pinned.yaml", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    except FileNotFoundError:
        return candidates
    pins = [p for p in cfg.get("pinned", []) if str(p.get("week")) == week]
    if not pins:
        return candidates
    pinned_urls = {p["url"] for p in pins}
    rest = [c for c in candidates if c.get("url") not in pinned_urls]
    top_score = max((c.get("final_score", 0) for c in rest), default=0)
    out = []
    for p in pins:
        out.append({
            "source_id": "pinned",
            "source_label": p.get("source_label", "Redaktionen"),
            "tier": 1,
            "type": "pinned",
            "title": p["title"],
            "url": p["url"],
            "summary": p.get("summary", ""),
            "published": p.get("published", ""),
            "pinned": True,
            "editor_note": " ".join(str(p.get("note", "")).split()),
            "must_mention": p.get("must_mention", []),
            "editor_facts": p.get("facts", []),
            "sources": p.get("sources", []),
            "_ai_score": {"score": 10, "lead_potential": 5, "actionable": False,
                          "swedish_relevance": 0,
                          "category": p.get("category", "Övrigt"),
                          "model_release": False, "release_status": "none",
                          "reason": "Redaktionellt prioriterad (pinned.yaml)"},
            "final_score": top_score + 10,
        })
    print(f"  📌 {len(out)} redaktionellt prioriterade nyheter först")
    return out + rest


def final_score(c: dict) -> float:
    """Beräkna slutgiltig viktad score med temporal decay."""
    ai = c.get("_ai_score", {})
    tier = c.get("tier", 4)
    weight = c.get("source_weight", 10)

    news = ai.get("score", 5)
    lead = ai.get("lead_potential", 3)
    actionable = ai.get("actionable", False)
    swedish = ai.get("swedish_relevance", 0)
    category = ai.get("category", "Övrigt")
    model_release = bool(ai.get("model_release", False))
    release_status = ai.get("release_status", "none")

    lead_eff = lead

    # Viktning:
    # news_value (0-10) ×3
    # lead_potential inkl. aktionabilitet (0-5) ×2
    # swedish (0-3) ×4
    # Ingen kategori-bonus eller kategori-bestraffning
    # tier-bonus: Tier 1 +2, Tier 2 +1, Tier 3 +0, Tier 4 -1
    tier_bonus = {1: 2, 2: 1, 3: 0}.get(tier, -1)
    kategori_bonus = KATEGORI_BONUS.get(category, 0)
    release_bonus = (
        MODEL_RELEASE_BONUS
        if model_release and release_status in {"released", "preview", "beta", "announced"}
        else 0
    )

    raw = (news * 3) + (lead_eff * 2) + (swedish * 4) + tier_bonus + kategori_bonus + release_bonus

    # Temporal decay: nyare = högre, äldre = lägre
    published = c.get("published")
    decay = 1.0
    if published:
        try:
            pub_date = datetime.fromisoformat(published.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            days_old = max(0, (now - pub_date).total_seconds() / 86400)
            decay = TEMPORAL_DECAY_PER_DAY ** days_old
        except (ValueError, TypeError):
            pass  # ingen decay om datumet inte går att parsea

    fatigue_penalty = c.get("_lead_fatigue_penalty", 0)
    return round((raw - fatigue_penalty) * decay, 1)


# ─── Huvudfunktion ────────────────────────────────────────────────────────────


def score(input_path: Path, output_path: Path) -> dict:
    """Kör scoring på dedupade kandidater."""
    with open(input_path) as f:
        data = json.load(f)

    candidates = data["candidates"]
    before = len(candidates)

    print(f"📊 Scoring: {before} kandidater\n")

    # Steg 1: Pre-filter
    candidates = pre_filter(candidates)

    # Steg 2: Ladda source weights från config
    try:
        import yaml
        with open(PIPELINE_DIR / "config" / "sources.yaml") as f:
            cfg = yaml.safe_load(f)
        feed_map = {f["id"]: f.get("weight", 10) for f in cfg.get("feeds", [])}
    except Exception:
        feed_map = {}

    for c in candidates:
        c["source_weight"] = feed_map.get(c.get("source_id", ""), 10)

    # Begränsa till topp 100 för AI-scoring, men reservera mekaniska
    # modellrelease-signaler först. Annars kan en viktig release från en
    # sekundär/signalkälla falla bort innan LLM:n ens får se den.
    candidates.sort(key=lambda c: (c.get("tier", 99), -c["source_weight"]))
    scoring_batch = prioritize_scoring_candidates(candidates, limit=100)
    print(f"  🎯 Skickar {len(scoring_batch)} till DeepSeek V4 Pro för scoring\n")

    # Batcha och scorea
    all_scores = []
    for batch_start in range(0, len(scoring_batch), BATCH_SIZE):
        batch = scoring_batch[batch_start:batch_start + BATCH_SIZE]
        idx_start = batch_start

        print(f"  🤖 Batch {batch_start//BATCH_SIZE + 1}: "
              f"artikel {idx_start}-{idx_start + len(batch) - 1}...", end=" ", flush=True)

        prompt = build_scoring_prompt(batch, idx_start)
        response = llm_call(prompt, SCORE_SYSTEM_PROMPT)

        if response:
            scores = parse_scores(response, batch, idx_start)
            all_scores.extend(scores)
            print(f"{len(scores)} scored ✅")
        else:
            all_scores.extend(_default_scores(batch, idx_start))
            print("failed ⚠️")

    fallback_count = sum(1 for s in all_scores if s.get("reason") == "API-fallback")
    fallback_ratio = fallback_count / len(scoring_batch) if scoring_batch else 1.0
    if fallback_ratio > 0.25:
        raise RuntimeError(
            f"AI-scoring underkänd: {fallback_count}/{len(scoring_batch)} "
            "kandidater fick API-fallback"
        )

    # Applicera AI-scores
    for i, c in enumerate(scoring_batch):
        if i < len(all_scores):
            c["_ai_score"] = all_scores[i]

    # Default scores för resten (inte i AI-batch)
    scored_ids = {id(c) for c in scoring_batch}
    for c in (c for c in candidates if id(c) not in scored_ids):
        c["_ai_score"] = {"score": 3, "lead_potential": 1, "actionable": False, "swedish_relevance": 0, "category": "Övrigt", "reason": "Ej i topp 100"}

    # Beräkna editorial fatigue innan final score. Detta hindrar att samma
    # leverantör (t.ex. Grok/xAI) blir huvudspår vecka efter vecka när andra
    # starka modell-/verktygsnyheter finns i batchen.
    recent_lead_counts = _recent_lead_entity_counts()
    fatigued_entities = {
        _entity_group(entity) for entity, count in recent_lead_counts.items()
        if count >= RECENT_LEAD_REPEAT_THRESHOLD
    }
    for c in candidates:
        entities = set(_candidate_entity_groups(c.get("title", "")))
        c["_lead_fatigue_penalty"] = (
            RECENT_LEAD_FATIGUE_PENALTY if entities & fatigued_entities else 0
        )

    # Beräkna final score
    for c in candidates:
        c["final_score"] = final_score(c)

    # Sortera efter final score (fallande)
    candidates.sort(key=lambda c: -c["final_score"])

    # Diversifiera topp-10: max 2 stories per företag/ämne
    candidates = _diversify_top(candidates, top_n=20, max_per_entity=2)

    candidates = _apply_pinned(candidates, output_path.stem)

    # Skriv output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = {
        "meta": {
            **data.get("meta", {}),
            "before_scoring": before,
            "after_prefilter": before - (before - len(candidates)),
            "after_scoring": len(candidates),
            "ai_batch_size": len(scoring_batch),
            "scored_at": datetime.now(timezone.utc).isoformat(),
        },
        "candidates": candidates,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # Sammanfattning
    print(f"\n{'─'*40}")
    print(f"📊 SCORING RESULTAT")
    print(f"  Före pre-filter:   {before}")
    print(f"  Efter pre-filter:  {len(candidates)}")
    print(f"  AI-scoreade:       {len(scoring_batch)}")
    print(f"  Topp 10:")
    for c in candidates[:10]:
        ai = c.get("_ai_score", {})
        print(f"  {'⭐' if ai.get('lead_potential', 0) >= 4 else '  '}"
              f" {c['final_score']:5.1f} | [{ai.get('category','?')}] "
              f"{c['title'][:70]}")
    print(f"  Output:            {output_path}")
    print(f"{'─'*40}")

    return {"before": before, "after": len(candidates)}


# ─── Diversifiering ────────────────────────────────────────────────────────────

# Kända företagsnyckelord för att identifiera ämneskoncentration
_ENTITY_KEYWORDS = [
    "openai", "anthropic", "google", "deepmind", "gemini", "meta", "microsoft",
    "nvidia", "xai", "grok", "elon musk", "apple", "ibm", "amazon",
    "aws", "azure", "oracle", "salesforce", "samsung", "intel",
    "amd", "arm", "tsmc", "qualcomm", "broadcom", "micron",
    "mistral", "deepseek", "qwen", "alibaba", "baidu", "tencent",
    "bytedance", "zhipu", "cohere", "stability", "hugging face",
    "midjourney", "runway", "openai", "perplexity",
    "reddit", "meta", "x (twitter)", "spacex", "tesla",
    "sie", "saab", "ericsson", "spotify", "klarna", "embracer",
    "hexagon", "sinch", "evolution",
]

def _extract_entities(title: str) -> list[str]:
    """Extrahera kända företagsnamn ur en titel."""
    title_lower = title.lower()
    found = []
    for kw in _ENTITY_KEYWORDS:
        if kw in title_lower:
            found.append(kw)
    return found


def _recent_lead_entity_counts() -> dict[str, int]:
    """Räkna vilka entities som varit lead i de senaste publicerade numren."""
    content_dir = Path.home() / "ai-bladet" / "content"
    if not content_dir.exists():
        return {}

    files = sorted(content_dir.glob("20*.md"))[-RECENT_LEAD_WINDOW:]
    counts: dict[str, int] = {}
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        # Frontmatter-lead räcker. Begränsa till innan stories för att inte räkna
        # hela numrets företagsmix som lead.
        lead_match = re.search(r"lead:\s*\n(.*?)(?:\nstories:|\nbriefs_)", text, re.DOTALL)
        lead_text = lead_match.group(1) if lead_match else text[:1200]
        for entity in set(_extract_entities(lead_text)):
            counts[entity] = counts.get(entity, 0) + 1
    return counts


def _entity_group(entity: str) -> str:
    """Normalisera alias till samma redaktionella entity."""
    aliases = {
        "grok": "xai",
        "elon musk": "xai",
        "deepmind": "google",
        "gemini": "google",
        "aws": "amazon",
        "azure": "microsoft",
    }
    return aliases.get(entity, entity)


def _candidate_entity_groups(title: str) -> list[str]:
    return [_entity_group(entity) for entity in _extract_entities(title)]


def _diversify_top(candidates: list[dict], top_n: int = 20, max_per_entity: int = 2) -> list[dict]:
    """Diversifiera topp-N så att inget företag/ämne har mer än max_per_entity stories.
    Behåll originalordning inom varje grupp — pusha ner överskjutande stories till efter topp-N."""
    if len(candidates) <= top_n:
        return candidates

    top = candidates[:top_n]
    rest = candidates[top_n:]

    # Räkna förekomst per entity i toppen
    entity_count: dict[str, int] = {}
    over_limit = []

    for c in top:
        title = c.get("title", "")
        entities = _candidate_entity_groups(title)
        if not entities:
            # Inget företagsnamn — behåll alltid
            continue

        # Använd första matchade entity som identifierare
        primary = entities[0]
        current = entity_count.get(primary, 0)
        if current >= max_per_entity:
            over_limit.append(c)
        else:
            entity_count[primary] = current + 1

    # Om inget över limit — returnera som det är
    if not over_limit:
        return candidates

    # Ta bort överlimit från top, stoppa in längst fram i rest
    for c in over_limit:
        top.remove(c)
    rest = over_limit + rest

    # Begränsa topp till original top_n (plocka från rest om färre)
    top.extend(rest[:top_n - len(top)])
    rest = rest[top_n - len(top):]

    return top + rest


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="AI-Bladet scoring")
    parser.add_argument("input", nargs="?", help="Input JSON (dedupade)")
    args = parser.parse_args()

    if args.input:
        input_path = Path(args.input)
    else:
        deduped = sorted(INPUT_DIR.glob("*.json"))
        if not deduped:
            print("Inga dedupade filer hittades.")
            sys.exit(1)
        input_path = deduped[-1]

    week = input_path.stem
    output_path = OUTPUT_DIR / f"{week}.json"

    result = score(input_path, output_path)
    sys.exit(0)
