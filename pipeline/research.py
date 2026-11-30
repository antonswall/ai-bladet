#!/usr/bin/env python3
"""
AI-Bladet — Research & Fact Brief (Pipeline Steg 4)
=====================================================
Hämtar full text för de bäst scoreade stories och skapar
fakta-briefs med DeepSeek V4 Pro.

Input:  output/scored/{YYYY-WW}.json
Output: output/researched/{YYYY-WW}.json
"""

import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

import requests

from editorial import brief_only, has_evidence, repo_candidate
from llm import llm_call
import trafilatura

# ─── Config ───────────────────────────────────────────────────────────────────

PIPELINE_DIR = Path(__file__).parent
INPUT_DIR = PIPELINE_DIR / "output" / "scored"
OUTPUT_DIR = PIPELINE_DIR / "output" / "researched"
JINA_BASE = "https://r.jina.ai"

MAX_STORIES = 15  # antal stories att researca
MAX_TEXT_CHARS = 5000  # max tecken per fulltext (sparar tokens)


# ─── Jina Reader ────────────────────────────────────────────────────────────


def extract_text(url: str) -> str:
    """Hämta full text via Jina Reader, fallback till trafilatura."""
    # Jina Reader
    try:
        r = requests.get(f"{JINA_BASE}/{url}", timeout=20,
                         headers={"User-Agent": "AI-Bladet/1.0"})
        if r.status_code == 200:
            header, separator, article = r.text.partition("Markdown Content:")
            if separator and not re.search(r"^Warning:", header, re.MULTILINE):
                if len(article.strip()) > 200:
                    return r.text.strip()[:MAX_TEXT_CHARS]
    except Exception as e:
        print(f"    ⚠️  Jina Reader error: {e}")

    return extract_direct_text(url)


def extract_direct_text(url: str) -> str:
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            text = trafilatura.extract(downloaded)
            if text:
                return text[:MAX_TEXT_CHARS]
    except Exception as e:
        print(f"    ⚠️  trafilatura error: {e}")

    return ""


def best_url(candidate: dict) -> str:
    """Välj bästa URL för en story (prioritera originell källa)."""
    urls = candidate.get("url", "")

    # Kolla om vi har ursprungs-URL (inte en media-aggregator)
    source_id = candidate.get("source_id", "")
    url = ""

    if isinstance(urls, str):
        url = urls
    elif isinstance(urls, list) and urls:
        url = urls[0]

    # Rensa URL
    if url:
        # Ta bort tracking-parametrar
        url = re.sub(r"\?utm_.*$", "", url)
        url = re.sub(r"\?ref=.*$", "", url)
        url = re.sub(r"#.*$", "", url)

    return url


def fetch_story(candidate: dict) -> dict:
    """Hämta full info för en story."""
    url = best_url(candidate)
    title = candidate.get("title", "Untitled")

    print(f"    📄 Fetching: {title[:60]}...", end=" ", flush=True)

    full_text = extract_text(url) if url else ""

    if full_text:
        print(f"{len(full_text)} chars")
    else:
        print("no text extracted")

    return {
        "full_text": full_text,
        "fetched_url": url if url else "",
        "fetch_success": bool(full_text and len(full_text) > 100),
    }


# ─── Fact Brief (DeepSeek V4 Pro) ────────────────────────────────────────────

BRIEF_SYSTEM = """Du är en AI-nyhetsresearcher. Din uppgift: extrahera en faktabrief från en artikel.

Briefen ska vara:
- Faktabaserad (INVENTERA INGENTING — bara det som står i texten)
- Strukturerad i rubriker
- Innehålla: nyckelfakta, siffror, citat, svensk vinkel, källa, PUBLICERINGSDATUM

Ta med belagda risker, etiska konflikter, politiska beslut och begränsningar
bland nyckelfakta, inte bara produktfördelar. Attribuera leverantörspåståenden.
Fånga vad som ändrats och vem det berör. För investeringar: skilj faktiskt
spenderade pengar från prognoser, annonserade åtaganden och marknadens tolkning.
Om källan bara innehåller en rubrik, en spärrsida eller navigering, returnera null.
Vid uteblivet släpp: skilj presentation, åtkomst, inställt släpp och stoppad
utveckling. Ange bara orsak om källan belägger den; annars okänd.
Vid AGI-debatt: skilj observationer, forskartolkningar och prognoser.
Var kortfattad. Hitta på ingenting. Publiceringsdatum är KRITISKT — leta efter datum i texten, URL, eller metadata."""


def create_brief(title: str, full_text: str, ai_score: dict) -> Optional[dict]:
    """Använd DeepSeek V4 Pro för att skapa en fakta-brief från texten."""
    if not full_text or len(full_text) < 100:
        return None

    prompt = f"""Extrahera en strukturerad faktabrief från följande nyhetsartikel.

TITEL: {title}
AI-KATEGORI: {ai_score.get('category', 'Ovrigt')}

ARTIKELTEXT:
{full_text[:4000]}

Svara med JSON-följande struktur:
{{
  "summary": "kort sammanfattning 2-3 meningar",
  "source_date": "YYYY-MM-DD (publiceringsdatum för artikeln — leta i text, URL eller metadata)",
  "key_facts": ["faktapunkt 1", "faktapunkt 2"],
  "numbers": [{{"value": "siffra/statistik", "context": "vad den betyder"}}],
  "quotes": [{{"text": "citat", "speaker": "vem"}}],
  "swedish_angle": "relevant för svenska läsare eller tom sträng",
  "source_quality": "original/high/medium/low"
}}
Om du inte hittar något datum, sätt source_date till "okänt"."""

    response = llm_call(prompt, BRIEF_SYSTEM, max_tokens=800)
    if not response:
        return None

    # Parse JSON — strippa markdown-block om Claude svarar med ```json
    try:
        clean = re.sub(r"^```(?:json)?\s*", "", response.strip(), flags=re.IGNORECASE)
        clean = re.sub(r"\s*```$", "", clean.strip())
        clean = re.sub(r",\s*([}\]])", r"\1", clean)
        json_match = re.search(r"\{.*\}", clean, re.DOTALL)
        if json_match:
            brief = json.loads(json_match.group(0))
            if has_evidence({"brief_success": True, "fact_brief": brief}):
                return brief
    except (json.JSONDecodeError, Exception) as e:
        print(f"    ⚠️  Brief parse error: {e}", file=sys.stderr)

    return None


# ─── Huvudfunktion ────────────────────────────────────────────────────────────


def research(input_path: Path, output_path: Path, max_stories: int = MAX_STORIES) -> dict:
    """Kör research på scoreade kandidater."""
    with open(input_path) as f:
        data = json.load(f)

    candidates = data["candidates"]
    print(f"🔬 Research: {len(candidates)} tillgängliga, bearbetar topp {max_stories}\n")

    eligible = [candidate for candidate in candidates if not repo_candidate(candidate)]
    selected = sorted(eligible, key=lambda c: brief_only(c, c.get("_ai_score", {})))[:max_stories]
    researched = []

    for i, c in enumerate(selected):
        score = c.get("final_score", 0)
        title = c.get("title", "Untitled")
        print(f"\n  [{i+1}/{max_stories}] ({score:.0f}p) {title[:70]}")

        # Steg 1: Hämta full text
        fetch_result = fetch_story(c)

        # Steg 2: Skapa faktabrief
        full_text = fetch_result["full_text"]
        ai_score = c.get("_ai_score", {})

        brief = None
        if fetch_result["fetch_success"]:
            print(f"    🧠 Briefing...", end=" ", flush=True)
            brief = create_brief(title, full_text, ai_score)
            if not brief and "\nMarkdown Content:" in full_text:
                direct_text = extract_direct_text(fetch_result["fetched_url"])
                if len(direct_text) >= 100:
                    full_text = direct_text
                    brief = create_brief(title, full_text, ai_score)
            if brief:
                print("OK ✅")
            else:
                print("failed ⚠️")

        if c.get("pinned"):
            brief = dict(brief or {"summary": c.get("summary", ""), "numbers": [],
                                   "quotes": [], "swedish_angle": ""})
            brief["key_facts"] = list(brief.get("key_facts", [])) + list(c.get("editor_facts", []))
            brief_ok = True
        else:
            brief_ok = brief is not None
        if brief:
            try:
                date.fromisoformat(str(brief.get("source_date")))
            except ValueError:
                published = str(c.get("published") or "")[:10]
                try:
                    brief["source_date"] = date.fromisoformat(published).isoformat()
                except ValueError:
                    brief["source_date"] = "okänt"

        researched.append({
            "source_id": c.get("source_id", ""),
            "source_label": c.get("source_label", ""),
            "tier": c.get("tier"),
            "score": score,
            "ai_score": ai_score,
            "category": ai_score.get("category", "Övrigt"),
            "lead_potential": ai_score.get("lead_potential", 1),
            "actionable": ai_score.get("actionable", False),
            "title": title,
            "pinned": bool(c.get("pinned")),
            "editor_note": c.get("editor_note", ""),
            "must_mention": c.get("must_mention", []),
            "url": fetch_result["fetched_url"],
            "full_text_excerpt": full_text[:500] if full_text else "",
            "fetch_success": fetch_result["fetch_success"],
            "brief_success": brief_ok,
            "sources": c.get("sources", []),
            "fact_brief": brief or {"summary": "Kunde inte extrahera text", "key_facts": []},
        })

    # Skriv output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = {
        "meta": {
            "week": input_path.stem,
            "stories_researched": len(researched),
            "fetch_success": sum(1 for r in researched if r["fetch_success"]),
            "brief_success": sum(1 for r in researched if r["brief_success"]),
            "research_time": datetime.now(timezone.utc).isoformat(),
        },
        "stories": researched,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # Sammanfattning
    success = output["meta"]["fetch_success"]
    brief_success = output["meta"]["brief_success"]
    print(f"\n{'─'*40}")
    print(f"📊 RESEARCH RESULTAT")
    print(f"  Stories researchade: {len(researched)}")
    print(f"  Fulltext hämtad:     {success}/{len(researched)}")
    print(f"  Giltiga fact briefs: {brief_success}/{len(researched)}")
    print(f"  Output:              {output_path}")
    print(f"{'─'*40}")

    return {"researched": len(researched), "success": success, "brief_success": brief_success}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="AI-Bladet research")
    parser.add_argument("input", nargs="?", help="Input JSON (scored)")
    parser.add_argument("--limit", type=int, default=MAX_STORIES, help="Max stories to research")
    args = parser.parse_args()

    if args.input:
        input_path = Path(args.input)
    else:
        scored = sorted(INPUT_DIR.glob("*.json"))
        if not scored:
            print("Inga scorede filer hittades.")
            sys.exit(1)
        input_path = scored[-1]

    week = input_path.stem
    output_path = OUTPUT_DIR / f"{week}.json"

    result = research(input_path, output_path, args.limit)
    minimum_briefs = min(6, args.limit)
    if result["brief_success"] < minimum_briefs:
        print(
            f"⛔ Research underkänd: {result['brief_success']}/{minimum_briefs} "
            "giltiga fact briefs",
            file=sys.stderr,
        )
        sys.exit(1)
    sys.exit(0)
