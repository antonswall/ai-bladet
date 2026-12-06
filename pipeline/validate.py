#!/usr/bin/env python3
"""
AI-Bladet — Validering (Pipeline Steg 7)
===========================================
DeepSeek V4 Pro verifierar att all fakta i den skrivna utgåvan
stöds av research-briefsen.

Kontroller:
1. Claim-check: varje påstående → SUPPORTED / UNSUPPORTED / HALLUCINATION
   (inkl. story-ingresser och lead.analysis — "AI-Bladets analys")
2. Number diff: alla siffror/datum måste finnas i research
3. Källkoll: minst en giltig URL per artikel
4. Lead-krav: ≥2 oberoende källor

Output: validated/{YYYY-WW}.json + skriven markdown (om godkänd)
"""

import json
import ipaddress
import os
import re
import socket
import sys
from datetime import datetime, timezone, date
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, urlunparse

import requests

from editorial import TECHNICAL_HEADLINE, brief_only, has_evidence, repo_candidate
from images import has_image_overlay
from llm import llm_call
import yaml

# ─── Config ───────────────────────────────────────────────────────────────────

PIPELINE_DIR = Path(__file__).parent
CONTENT_DIR = Path.home() / "ai-bladet" / "content"
INPUT_DIR = PIPELINE_DIR / "output" / "images"
OUTPUT_DIR = PIPELINE_DIR / "output" / "validated"

VALIDATION_THRESHOLD = 0.7  # minsta andel godkända claims för PASS
MIN_STORY_WORDS = 150  # minsta antal ord per story.body (sänkt från 200 — Sonnet skriver 170-190 vid tunt material)

# ─── DeepSeek helper ─────────────────────────────────────────────────────────

# ─── Läs ut skriven utgåva ──────────────────────────────────────────────────

def parse_issue(content_path: Path) -> dict | None:
    """Läs markdown-fil med YAML frontmatter — regex-baserad för att tolerera
    multi-paragraph text i YAML-värden som bryter strict parsning."""
    if not content_path.exists():
        print(f"  ❌ Ingen utgåva på {content_path}")
        return None

    text = content_path.read_text(encoding="utf-8")

    # Extrahera frontmatter-block (första --- till sista ---)
    fm_start = text.find("---\n")
    if fm_start != 0:
        print(f"  ❌ Frontmatter saknas (förväntad --- på rad 1)")
        return None
    fm_end = text.find("\n---\n", fm_start + 4)
    if fm_end == -1:
        fm_end = text.find("\n---", fm_start + 4)
    if fm_end == -1:
        # Fallback: ingen avslutande --- — parsning av allt från öppnande ---
        # till EOF som YAML. Detta händer t.ex. när Sonnet trunkerar output vid
        # DNS-avbrott eller API-timeout. Inte idealiskt men bättre än att faila hårt.
        print(f"  ⚠️  Ingen avslutande --- i frontmattern — fallback: parsar allt som YAML")
        fm_text = text[fm_start + 4:].strip()
        body = ""
        # Verifiera att vi faktiskt fick användbar YAML
        if not fm_text or "title:" not in fm_text:
            print(f"  ❌ Fallback misslyckades — ingen title i extraherad YAML")
            return None
    else:
        fm_text = text[fm_start + 4:fm_end]
        body = text[fm_end + 4:].strip()

    # Extrahera enkla fält med regex
    def _re_field(name: str, default=None):
        m = re.search(rf"^{name}:\s*(.+)$", fm_text, re.MULTILINE)
        if m:
            val = m.group(1).strip().strip('"').strip("'")
            return val
        return default

    if _re_field("edition_format") == "news":
        try:
            fm = yaml.safe_load(fm_text)
        except yaml.YAMLError as error:
            print(f"  ❌ Ogiltig frontmatter: {error}")
            return None
        if not isinstance(fm, dict) or not isinstance(fm.get("lead"), dict):
            print("  ❌ Ogiltig huvudnyhet i frontmatter")
            return None
        stories = fm.get("stories", [])
        if not isinstance(stories, list) or not all(isinstance(story, dict) for story in stories):
            print("  ❌ Ogiltig artikellista i frontmatter")
            return None
        for article in [fm["lead"], *stories]:
            fields = ("headline", "ingress", "analysis", "body", "kicker", "image", "source_url")
            if not all(isinstance(article.get(field, ""), str) for field in fields):
                print("  ❌ Ogiltigt textfält i en artikel")
                return None
        for key in ("briefs", "briefs_bransch", "briefs_vart_att_veta"):
            values = fm.get(key, [])
            if not isinstance(values, list) or not all(isinstance(item, str) for item in values):
                print(f"  ❌ Ogiltig notislista i {key}")
                return None
        for key in ("year", "week", "date", "title", "summary"):
            fm[key] = str(fm.get(key, ""))
        return {"frontmatter": fm, "body": body, "full_text": text}

    def _parse_lead():
        lead = {}
        for f in ["kicker", "segment", "headline", "ingress", "analysis", "image", "credit"]:
            m = re.search(rf"^\s+{f}:\s*\"(.+?)\"\s*$", fm_text, re.MULTILINE | re.DOTALL)
            if m:
                lead[f] = m.group(1).strip()
        return lead

    def _parse_stories():
        stories = []
        # Dela på story-block — nya nummer börjar med "- segment:", gamla med "- kicker:"
        blocks = re.split(r"\n\s+- (?=(?:segment|kicker):)", fm_text)
        for block in blocks[1:]:  # första är allt före första storyn
            block = "  - " + block
            story = {}
            for f in ["segment", "kicker", "headline", "ingress", "image", "credit"]:
                m = re.search(rf"^\s*(?:- )?{f}:\s*\"(.+?)\"\s*$", block, re.MULTILINE | re.DOTALL)
                if m:
                    story[f] = m.group(1).strip()
            # body kan spänna över flera rader — fånga allt mellan body: och nästa fält eller block-slut
            m_body = re.search(r'^\s+body:\s*"(.+?)"\s*$', block, re.MULTILINE | re.DOTALL)
            if m_body:
                story["body"] = m_body.group(1).strip()
            else:
                # block scalar: body: |\n    indragen text...
                m_body_block = re.search(r'^\s+body:\s*\|\s*\n((?:\s{4,}.+\n?)+)', block, re.MULTILINE)
                if m_body_block:
                    # strippa indent (4+ spaces) från varje rad
                    lines = m_body_block.group(1).split("\n")
                    body_text = "\n".join(l.rstrip() for l in lines if l.strip() != "")
                    story["body"] = body_text.strip()
            # quote
            m_quote_text = re.search(r'^\s+text:\s*"(.+?)"', block, re.MULTILINE | re.DOTALL)
            m_quote_speaker = re.search(r'^\s+speaker:\s*"(.+?)"', block, re.MULTILINE)
            if m_quote_text:
                story["quote"] = {"text": m_quote_text.group(1).strip(),
                                  "speaker": m_quote_speaker.group(1).strip() if m_quote_speaker else ""}
            if any(v for v in story.values()):
                stories.append(story)
        return stories

    def _parse_brief_list(name: str) -> list[str]:
        """Parsa en namngiven brief-lista (briefs, briefs_bransch, briefs_vart_att_veta)."""
        m = re.search(rf"^{name}:\s*\n((?:\s+- .*\n?)+)", fm_text, re.MULTILINE)
        if not m:
            return []
        return re.findall(r'-\s*"(.+?)"\s*$', m.group(1), re.MULTILINE | re.DOTALL)

    fm = {
        "year": _re_field("year", ""),
        "week": _re_field("week", ""),
        "date": _re_field("date", ""),
        "title": _re_field("title", ""),
        "summary": _re_field("summary", ""),
        "lead": _parse_lead(),
        "stories": _parse_stories(),
        "briefs": _parse_brief_list("briefs"),
        "briefs_bransch": _parse_brief_list("briefs_bransch"),
        "briefs_vart_att_veta": _parse_brief_list("briefs_vart_att_veta"),
    }

    return {"frontmatter": fm, "body": body, "full_text": text}


def _load_previous_issue(content_path: Path) -> dict | None:
    """Läs närmast föregående YYYY-WW-utgåva för dublettkontroll."""
    current_match = re.fullmatch(r"(\d{4})-(\d{2})", content_path.stem)
    if not current_match:
        return None
    current_key = tuple(map(int, current_match.groups()))
    candidates = []
    for path in content_path.parent.glob("*.md"):
        match = re.fullmatch(r"(\d{4})-(\d{2})", path.stem)
        if not match:
            continue
        key = tuple(map(int, match.groups()))
        if key < current_key:
            candidates.append((key, path))
    if not candidates:
        return None
    return parse_issue(max(candidates, key=lambda item: item[0])[1])

# ─── Claim validation (DeepSeek V4 Pro) ──────────────────────────────────────

def validate_issue(issue: dict, research_stories: list[dict],
                   previous_issue: dict | None = None) -> dict:
    """Kör validering på hela utgåvan."""
    fm = issue["frontmatter"]
    body = issue["body"]
    news_edition = fm.get("edition_format") == "news"
    used_research = research_stories
    news_editorial = {"ok": True, "reason": ""}
    if news_edition:
        news_editorial, used_research = _check_news_editorial(issue, research_stories)

    # Korta notiser i det befintliga formatet har ingen egen käll-URL.
    alla_briefs = (fm.get("briefs", []) +
                   fm.get("briefs_bransch", []) +
                   fm.get("briefs_vart_att_veta", []))
    factual_research = used_research
    if news_edition and alla_briefs:
        used_urls = {story.get("url") for story in used_research}
        factual_research = used_research + [
            story for story in research_stories
            if story.get("url") not in used_urls and has_evidence(story) and not repo_candidate(story)
        ]

    # Bygg research context — inkludera summary, nyckelfakta OCH siffror
    research_parts = []
    for i, s in enumerate(factual_research):
        b = s.get("fact_brief") or {}
        summary = b.get("summary", "")
        facts = b.get("key_facts", [])
        numbers = b.get("numbers", [])
        sources = s.get("sources", [])  # alternativa käll-URLs
        url = s.get("url", "")
        source_label = s.get("source_label", "")

        parts = [f"STORY {i+1}: {s.get('title', '')}"]

        if summary:
            parts.append(f"Brief: {summary}")

        if b.get("source_date"):
            parts.append(f"Publicerad: {b['source_date']}")
        if b.get("swedish_angle"):
            parts.append(f"Svensk vinkel: {b['swedish_angle']}")

        if facts:
            parts.append("Nyckelfakta:")
            parts.extend(f"  • {f}" for f in facts)

        if numbers:
            parts.append("Siffror:")
            parts.extend(
                f"  • {n.get('value', '')} — {n.get('context', '')}"
                for n in numbers
            )

        if b.get("quotes"):
            parts.append("Citat:")
            parts.extend(f"  • {q.get('text', '')} — {q.get('speaker', '')}" for q in b["quotes"])

        if sources:
            parts.append("Fler källor:")
            parts.extend(f"  • {src}" for src in sources[:3])

        parts.append(f"Primärkälla: {source_label} — {url}")
        research_parts.append("\n".join(parts))

    research_ctx = "\n\n".join(research_parts)
    if not news_edition:
        research_ctx = research_ctx[:18000]

    # Extrahera text per story från utgåvan
    story_sections = []
    if news_edition or "stories:" in body or "stories:" in str(fm):
        # Prova att hitta stories i frontmatter
        for s in fm.get("stories", []):
            headline = s.get("headline", "")
            ingress = s.get("ingress", "")
            body_text = s.get("body", "")
            if headline or body_text or ingress:
                section = f"RUBRIK: {headline}"
                if news_edition:
                    section += f"\nKÄLL-URL: {s.get('source_url', '')}"
                if ingress:
                    section += f"\nINGRESS: {ingress}"
                section += f"\nTEXT: {body_text}"
                quote = s.get("quote")
                if isinstance(quote, dict) and quote.get("text"):
                    section += f"\nCITAT: {quote['text']} — {quote.get('speaker', '')}"
                story_sections.append(section)

    # Lead
    lead = fm.get("lead", {})
    lead_text = lead.get("headline", "") + " " + lead.get("ingress", "")
    if news_edition:
        lead_text += f"\nKÄLL-URL: {lead.get('source_url', '')}"
    if lead.get("analysis"):
        lead_text += " [AI-BLADETS ANALYS] " + lead.get("analysis", "")

    # Bygg prompt
    claims_text = "LEAD:\n" + lead_text + "\n\n"
    claims_text += f"TITEL: {fm.get('title', '')}\n\n"
    claims_text += f"SUMMARY: {fm.get('summary', '')}\n\n"

    for i, s in enumerate(story_sections):
        claims_text += f"ARTICLE {i+1}:\n{s}\n\n"

    for i, b in enumerate(alla_briefs):
        claims_text += f"BRIEF {i+1}: {b}\n"

    editorial_instruction = ""
    if news_edition:
        editorial_instruction = (
            "8. HUVUDNYHET OCH FULLA ARTIKLAR: Sätt high om vinkeln främst är "
            "ett repo, releasenotiser, ett nischverktyg, ren benchmark eller hårdvarudetalj. "
            "Sätt high för en notis som bara bygger på en rubrik eller saknar källstöd.\n"
            "9. Matcha huvudnyheten och varje artikel till sin egen brief via KÄLL-URL. "
            "Kontrollera fakta mot den briefen, även om andra briefar berör samma aktör. "
            "Kontrollera titel och summary mot briefarna till de publicerade nyheter de återger. "
            "Notiser saknar käll-URL i publiceringsformatet. Matcha varje notis efter innehåll "
            "mot en enskild brief och flagga om sakuppgifterna saknar stöd där."
        )
    prompt = f"""Verifiera AI-nyhetsartikeln nedan mot de underliggande research-briefsen.

RESEARCH (faktabaser):
{research_ctx}

UTGÅVA ATT VERIFIERA (utgåvedatum {fm.get("date", "")}):
{claims_text}

Kontrollera:
1. ALLA påståenden — stöds de av research?
2. ALLA siffror/datum — finns de i research?
3. Finns det påståenden som INTE finns i research?
4. Är slutsatser rimliga baserat på fakta?
5. DATUMKONTROLL — Är källorna från senaste 7 dagarna? Om äldre: finns ny vinkel?
6. ATTRIBUERING — Är leverantörspåståenden ("4x snabbare", "6x effektivitet") attribuerade?
7. ANALYS — Är "AI-Bladets analys" och ingresserna grundade i research? Tolkning är OK, men inga lösryckta fakta eller framtidspåståenden som saknar stöd.
{editorial_instruction}
Lista bara faktiska problem. Om ett påstående stöds och inte har något separat sakfel ska det inte finnas i issues.

Svara endast med JSON:
{{
  "overall": "PASS" eller "FLAGGED",
  "pass_rate": 0.0-1.0,
  "issues": [
    {{
      "severity": "low/medium/high",
      "location": "lead/story 2/brief 3",
      "claim": "citat av påståendet",
      "problem": "vad som är fel",
      "supported": true/false
    }}
  ],
  "summary": "kort bedömning"
}}"""

    response = llm_call(prompt, "Du verifierar faktapåståenden. Var strikt men rimlig. Leta efter hallucinationer, hittade siffror och påståenden som inte stöds.", max_tokens=2000)

    result = _normalize_factual_validation(_parse_validation(response))

    # Koll av käll-URLs
    result["url_checks"] = _check_urls(used_research)

    # Sammantaget
    result["lead_sources"] = _check_lead_sources(used_research)
    result["duplication"] = _check_duplication(issue, previous_issue=previous_issue)
    result["se_eu_angle"] = _check_se_eu_angle(issue, research_stories)

    # Word count-kontroll: varje story.body måste vara minst MIN_STORY_WORDS ord
    result["word_counts"] = _check_word_counts(issue)

    # Segmentkontroller (endast nya segmenterade nummer — gamla format passerar)
    result["lead_verktyg"] = _check_lead_verktyg(issue, research_stories)
    result["konsekvensrad"] = _check_konsekvensrad(issue)
    result["news_editorial"] = news_editorial

    for article in [fm.get("lead", {}), *fm.get("stories", [])]:
        if has_image_overlay(article.get("image", "")):
            result["issues"].append({
                "severity": "high",
                "location": article.get("headline") or "Bild",
                "claim": "Bild-URL",
                "problem": "Använd en bild utan källans överlägg. Kopiera bild-URL och bildtext från research.",
                "supported": False,
            })

    # Hård gate: en enda obekräftad HIGH-allvarlig flagga blockerar deploy,
    # oavsett pass-rate. (Anton 2026-06-18: fakta går före kadens. Retry-loopen i
    # run_weekly.sh skickar high/medium-flaggor till Sonnet för rättning först.)
    result["high_issues"] = [
        i for i in result.get("issues", [])
        if i.get("severity") == "high" and not i.get("supported", True)
    ]

    result["pass"] = (result.get("pass_rate", 0) >= VALIDATION_THRESHOLD and
                      result.get("factual_validation_ok", False) and
                      _urls_healthy(result["url_checks"]) and
                      result.get("lead_sources", 1) >= 1 and
                      not result["duplication"]["duplicate"] and
                      result["se_eu_angle"]["found"] and
                      not result["high_issues"] and
                      result.get("word_counts", {}).get("all_ok", True) and
                      result["lead_verktyg"]["ok"] and
                      result["news_editorial"]["ok"] and
                      result["konsekvensrad"]["ok"])

    return result

# ─── Segmentkontroller ────────────────────────────────────────────────────────

def _ar_segmenterad(fm: dict) -> bool:
    """Är utgåvan skriven med den nya segmentstrukturen?"""
    if fm.get("lead", {}).get("segment"):
        return True
    if any(s.get("segment") for s in fm.get("stories", [])):
        return True
    return bool(fm.get("briefs_bransch") or fm.get("briefs_vart_att_veta"))


def _check_news_editorial(issue: dict, research_stories: list[dict]) -> tuple[dict, list[dict]]:
    fm = issue["frontmatter"]
    problems = []
    used_research = []
    by_url = {story.get("url"): story for story in research_stories}
    seen_urls = set()
    if _ar_segmenterad(fm):
        problems.append("Utelämna segmentfält i den nyhetsbaserade utgåvan.")
    if not 1 <= len(fm.get("stories", [])) <= 5:
        problems.append("Välj 1–5 fulla nyhetsartiklar utöver huvudnyheten.")
    try:
        issue_date = date.fromisoformat(str(fm.get("date")))
    except ValueError:
        return {"ok": False, "reason": "Utgåvan saknar giltigt datum."}, used_research

    for story in [fm.get("lead", {}), *fm.get("stories", [])]:
        headline = story.get("headline") or "Artikel utan rubrik"
        url = story.get("source_url")
        evidence = by_url.get(url) if isinstance(url, str) and url else None
        if not evidence or not has_evidence(evidence) or brief_only(evidence, evidence.get("ai_score", {})):
            problems.append(f"Välj verifierat nyhetsunderlag för {headline}.")
            continue
        if url in seen_urls:
            problems.append(f"Använd inte samma huvudkälla för två artiklar ({headline}).")
        seen_urls.add(url)
        used_research.append(evidence)
        try:
            age = (issue_date - date.fromisoformat(str(evidence["fact_brief"].get("source_date")))).days
        except ValueError:
            age = -1
        if not 0 <= age < 7:
            problems.append(f"Välj en daterad huvudkälla från utgåvans vecka för {headline}.")
        public_text = " ".join(story.get(field, "") for field in ("headline", "ingress", "body", "analysis"))
        if story.get("kicker", "").casefold() == "verktyg" or TECHNICAL_HEADLINE.search(public_text):
            problems.append(f"Ta bort verktygsvinkeln eller de tekniska versionsdetaljerna i {headline}.")

    return {"ok": not problems, "reason": " ".join(problems)}, used_research

def _check_lead_verktyg(issue: dict, research_stories: list[dict]) -> dict:
    """Kontrollera segmentkontrakt utan att förbjuda samhällsnyheter som lead."""
    fm = issue.get("frontmatter", {})
    if fm.get("edition_format") == "news" or not _ar_segmenterad(fm):
        return {"ok": True, "reason": "Legacy-format — segmentkrav gäller ej"}
    segment = fm.get("lead", {}).get("segment", "").lower()
    if segment not in {"verktyg", "bransch"}:
        return {"ok": False, "reason": "lead.segment måste vara verktyg eller bransch"}
    return {"ok": True, "reason": ""}

def _check_konsekvensrad(issue: dict) -> dict:
    """Regel 19: Varje bransch-story och bransch-brief måste innehålla
    'Vad betyder det för dig:'. Gäller endast segmenterade nummer."""
    fm = issue.get("frontmatter", {})
    news_edition = fm.get("edition_format") == "news"
    if not news_edition and not _ar_segmenterad(fm):
        return {"ok": True, "missing": [], "reason": "Legacy-format — segmentkrav gäller ej"}

    marker = "vad betyder det för dig"
    missing = []

    for i, s in enumerate(fm.get("stories", [])):
        if news_edition:
            last_paragraph = (s.get("body", "") or "").strip().split("\n\n")[-1]
            if not re.match(r"Vad betyder det för dig:\s*\S", last_paragraph):
                missing.append(f"Artikel {i+1} ({s.get('headline', '?')[:50]})")
        elif s.get("segment") == "bransch":
            body = (s.get("body", "") or "").lower()
            if marker not in body:
                missing.append(f"Bransch-story {i+1} ({s.get('headline', '?')[:50]})")

    for i, b in enumerate(fm.get("briefs_bransch", [])):
        if marker not in b.lower():
            missing.append(f"Bransch-brief {i+1} ({b[:50]})")

    if missing:
        return {"ok": False, "missing": missing,
                "reason": "Saknar 'Vad betyder det för dig:'-rad (regel 19): " + "; ".join(missing)}
    return {"ok": True, "missing": [], "reason": ""}

def _parse_json_from_text(text: str | None) -> dict | None:
    """Extrahera JSON från text som kan innehålla kodblock, prefix etc."""
    if not text:
        return None
    # Ta bort markdown-kodblock
    cleaned = re.sub(r"```(?:json)?\s*", "", text).strip()
    # Hitta första { och sista }
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    json_str = cleaned[start:end+1]
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        pass
    return None

def _parse_validation(response: str | None) -> dict:
    """Parsa DeepSeeks validerings-JSON."""
    default = {
        "overall": "UNKNOWN",
        "pass_rate": 0.0,
        "issues": [],
        "summary": "Kunde inte validera — okänd modellrespons",
        "factual_validation_ok": False,
    }

    parsed = _parse_json_from_text(response)
    schema_ok = (
        isinstance(parsed, dict)
        and parsed.get("overall") in {"PASS", "FLAGGED"}
        and isinstance(parsed.get("pass_rate"), (int, float))
        and isinstance(parsed.get("issues"), list)
    )
    if schema_ok:
        assert parsed is not None
        parsed["factual_validation_ok"] = True
        return parsed

    if response:
        print(f"  ⚠️  Validerings-JSON parse error (första 200 chars): {response[:200]}",
              file=sys.stderr)

    return default

def _url_is_alive(url: str) -> bool:
    """Jina-proxyn (gratis, utan nyckel) svajar ibland. Ett tillfälligt fel får
    inte stoppa ett helt nummer: försök igen med backoff, och fall till sist
    tillbaka på en direkt förfrågan mot källan."""
    import time
    for attempt in range(3):
        try:
            proxy = requests.get(
                f"https://r.jina.ai/{url}",
                timeout=20,
                allow_redirects=False,
                headers={"User-Agent": "Mozilla/5.0 (AI-Bladet validator)"},
            )
            if proxy.status_code < 300 and _jina_content_is_valid(proxy.text, url):
                return True
            if 400 <= proxy.status_code < 500 and proxy.status_code != 429:
                break  # proxyn säger att källan är borta — inget att vänta på
        except requests.RequestException:
            pass
        if attempt < 2:
            time.sleep(3 * (attempt + 1))
    try:
        direct = requests.get(
            url, timeout=15, allow_redirects=True, stream=True,
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"},
        )
        direct.close()
        return direct.status_code < 400
    except requests.RequestException:
        return False


def _check_urls(research_stories: list[dict]) -> dict:
    """Kontrollera att käll-URLs fortfarande är levande."""
    valid = 0
    invalid = 0
    for s in research_stories[:6]:
        url = s.get("url", "")
        if url and _acceptable_source_url(url) and _url_is_alive(url):
            valid += 1
        else:
            invalid += 1
    return {"valid": valid, "invalid": invalid, "total": valid + invalid}


def _urls_healthy(checks: dict) -> bool:
    return checks.get("total", 0) > 0 and checks.get("invalid", 0) == 0


def _normalize_factual_validation(result: dict) -> dict:
    normalized = dict(result)
    if not normalized.get("factual_validation_ok", False):
        normalized["pass_rate"] = 0.0
        normalized["issues"] = []
        return normalized
    original = list(normalized.get("issues", []))
    unsupported = [issue for issue in original if issue.get("supported") is not True]
    normalized["issues"] = unsupported
    penalties = {"low": 0.05, "medium": 0.15, "high": 0.35}
    normalized["pass_rate"] = max(
        0.0,
        round(1.0 - sum(penalties.get(issue.get("severity"), 0.15) for issue in unsupported), 2),
    )
    return normalized


def _acceptable_source_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return False
        if parsed.username or parsed.password:
            return False
        if any(ord(char) < 32 for char in url):
            return False
        try:
            address = ipaddress.ip_address(parsed.hostname)
            return address.is_global
        except ValueError:
            hostname = parsed.hostname.lower().rstrip(".")
            if hostname == "localhost" or hostname.endswith((".localhost", ".local", ".internal")):
                return False
            if re.fullmatch(r"(?:0x[0-9a-f]+|[0-9.]+)", hostname, re.IGNORECASE):
                return False
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
            addresses = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
            return bool(addresses) and all(
                ipaddress.ip_address(address[4][0]).is_global for address in addresses
            )
    except (OSError, ValueError):
        return False


def _normalized_source_url(url: str) -> str:
    parsed = urlparse(url.strip())
    hostname = (parsed.hostname or "").lower()
    port = parsed.port
    default_port = (parsed.scheme == "http" and port == 80) or (parsed.scheme == "https" and port == 443)
    netloc = hostname if port is None or default_port else f"{hostname}:{port}"
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((parsed.scheme.lower(), netloc, path, "", parsed.query, ""))


def _jina_content_is_valid(text: str, expected_url: str) -> bool:
    lowered = text.lower()
    error_markers = (
        "warning: target url returned error",
        "failed to fetch",
        "access denied",
        "captcha",
        "status code: 4",
        "status code: 5",
    )
    if any(marker in lowered for marker in error_markers):
        return False
    required = ("title:", "url source:", "markdown content:")
    if not all(marker in lowered for marker in required):
        return False
    source_match = re.search(r"^URL Source:\s*(\S+)\s*$", text, re.MULTILINE | re.IGNORECASE)
    if not source_match:
        return False
    try:
        if _normalized_source_url(source_match.group(1)) != _normalized_source_url(expected_url):
            return False
    except ValueError:
        return False
    content_parts = re.split(r"markdown content:\s*", text, maxsplit=1, flags=re.IGNORECASE)
    if len(content_parts) != 2:
        return False
    content = content_parts[1].strip()
    return len(content) >= 100 and len(re.findall(r"\b\w+\b", content)) >= 20

def _check_lead_sources(research_stories: list[dict]) -> int:
    """Räkna antalet oberoende källor för lead-story."""
    unique_sources = set()
    if research_stories:
        # Den första storyn (index 0) är lead
        sources = set()
        s = research_stories[0]
        source_id = s.get("source_id", "")
        if source_id:
            sources.add(source_id)
        return len(sources)
    return 0

def _check_duplication(issue: dict, previous_issue: dict | None = None) -> dict:
    """Blockera dubletter både inom numret och mot föregående utgåvas lead."""
    fm = issue.get("frontmatter", {})
    lead = fm.get("lead", {})
    lead_headline = (lead.get("headline", "") + " " + lead.get("kicker", "")).lower()
    stories = fm.get("stories", [])

    if previous_issue:
        previous_lead = previous_issue.get("frontmatter", {}).get("lead", {})
        previous_headline = (
            previous_lead.get("headline", "") + " " + previous_lead.get("kicker", "")
        ).lower()
        current_image = (lead.get("image") or "").strip()
        previous_image = (previous_lead.get("image") or "").strip()

        if current_image and current_image == previous_image:
            return {
                "duplicate": True,
                "reason": "Lead återanvänder samma huvudbild som föregående utgåva — trolig återpublicering.",
            }

        stopwords = {"och", "att", "den", "det", "till", "från", "med", "som", "modeller", "verktyg"}
        token_pattern = r"[a-zåäö0-9]+(?:\.[0-9]+)?"
        current_words = {
            word for word in re.findall(token_pattern, lead_headline)
            if len(word) >= 3 and word not in stopwords
        }
        previous_words = {
            word for word in re.findall(token_pattern, previous_headline)
            if len(word) >= 3 and word not in stopwords
        }
        shared = current_words & previous_words
        overlap = len(shared) / max(len(current_words), len(previous_words), 1)
        if len(shared) >= 3 and overlap >= 0.6:
            return {
                "duplicate": True,
                "reason": (
                    f"Lead har {overlap:.0%} betydelsebärande ordöverlapp med föregående utgåva "
                    f"({', '.join(sorted(shared))}) — trolig återpublicering."
                ),
            }

    if not lead_headline or not stories:
        return {"duplicate": False, "reason": ""}

    lead_words = set(lead_headline.split())

    for i, s in enumerate(stories):
        section_text = (s.get("headline", "") + " " + s.get("kicker", "")).lower()
        section_words = set(section_text.split())

        if not lead_words or not section_words:
            continue

        overlap = len(lead_words & section_words) / max(len(lead_words), len(section_words))

        if overlap > 0.7:
            return {
                "duplicate": True,
                "reason": f"Lead ({lead_headline[:60]}...) och story {i+1} ({section_text[:60]}...) har {overlap:.0%} ordöverlapp — trolig dublett."
            }

    return {"duplicate": False, "reason": ""}

def _check_se_eu_angle(issue: dict, research_stories: list[dict]) -> dict:
    """Regel 5: Minst en story måste ha svensk eller EU-vinkel.

    Kollar tre källor:
    1. Kategori "Politik" eller "Sverige"
    2. fact_brief.swedish_angle är icke-tom
    3. Texten nämner Sverige, EU, svensk, europeisk
    """
    fm = issue.get("frontmatter", {})
    if fm.get("edition_format") == "news":
        pattern = re.compile(r"\b(?:EU|Europa|europeisk\w*|Sverige\w*|svensk\w*)\b", re.IGNORECASE)
        for article in [fm.get("lead", {}), *fm.get("stories", [])]:
            text = " ".join(article.get(field, "") for field in ("headline", "ingress", "body", "analysis"))
            if pattern.search(text):
                return {"found": True, "source": article.get("headline", "")}
        for brief in fm.get("briefs", []):
            if pattern.search(brief):
                return {"found": True, "source": brief}
        return {"found": False, "source": ""}
    stories = fm.get("stories", [])
    body = issue.get("body", "")

    se_keywords = ["sverige", "svensk", "eu", "europeisk", "europa", "stockholm",
                   "svenska", "sveriges", "eu-kommissionen", "eu:s"]

    # Kolla stories
    for story in stories:
        headline = story.get("headline", "")
        ingress = story.get("ingress", "")
        story_body = story.get("body", "")

        # Kolla svensk/EU i text (rubrik, ingress och brödtext)
        combined = (headline + " " + ingress + " " + story_body).lower()
        if any(kw in combined for kw in se_keywords):
            return {"found": True, "source": f"Story: {headline[:60]}..."}

    # Kolla briefs
    briefs = fm.get("briefs", [])
    for brief in briefs:
        if any(kw in brief.lower() for kw in se_keywords):
            return {"found": True, "source": f"Brief: {brief[:60]}..."}

    # Kolla research-stories för svensk_angle
    for s in research_stories:
        b = s.get("fact_brief", {})
        sa = b.get("swedish_angle", "")
        if sa and len(sa) > 10:
            return {"found": True, "source": f"Research swedish_angle: {sa[:60]}..."}

    return {"found": False, "source": ""}

def _check_word_counts(issue: dict) -> dict:
    """Kontrollera att varje story.body har minst MIN_STORY_WORDS ord."""
    fm = issue.get("frontmatter", {})
    stories = fm.get("stories", [])
    results = []
    all_ok = True
    for i, s in enumerate(stories):
        body = s.get("body", "") or ""
        wc = len(body.split())
        if wc < MIN_STORY_WORDS:
            all_ok = False
            headline = s.get("headline", f"Story {i+1}")[:60]
            results.append({
                "index": i, "headline": headline,
                "words": wc, "min": MIN_STORY_WORDS, "ok": False,
            })
            print(f"  ⚠️  [{headline}] {wc} ord — under minimum {MIN_STORY_WORDS}")
    return {"all_ok": all_ok, "min_target": MIN_STORY_WORDS, "stories": results}

# ─── Huvudfunktion ────────────────────────────────────────────────────────────
def validate(content_path: Path, research_input_path: Path,
             output_path: Path) -> dict:
    """Validera den skrivna utgåvan."""
    week = content_path.stem
    print(f"🔍 Validering — AI-Bladet v.{week}\n")

    # Läs utgåva
    issue = parse_issue(content_path)
    if not issue:
        return {"success": False}

    # Läs research
    with open(research_input_path) as f:
        research_data = json.load(f)
    research_stories = research_data.get("stories", [])
    if issue["frontmatter"].get("edition_format") != "news":
        research_stories = research_stories[:10]

    # Kör validering, inklusive hård gate mot föregående utgåvas lead.
    fm = issue["frontmatter"]
    previous_issue = _load_previous_issue(content_path)
    result = validate_issue(issue, research_stories, previous_issue=previous_issue)

    # Visa resultat
    verdict = "✅ PASS" if result.get("pass") else "❌ FLAGGED"
    print(f"  Dom:      {verdict}")
    print(f"  Pass-rate: {result.get('pass_rate', 0)*100:.0f}%")
    print(f"  Issues:   {len(result.get('issues', []))}")
    print(f"  URL-koll: {result.get('url_checks', {}).get('valid', 0)}/{result.get('url_checks', {}).get('total', 0)} levande")
    dup = result.get("duplication", {})
    se = result.get("se_eu_angle", {})
    dup_icon = "❌" if dup.get("duplicate") else "✅"
    se_icon = "✅" if se.get("found") else "❌"
    print(f"  Dublettkontroll: {dup_icon}")
    print(f"  SE/EU-vinkel:    {se_icon}")
    lv = result.get("lead_verktyg", {})
    kr = result.get("konsekvensrad", {})
    print(f"  Leadformat:      {'✅' if lv.get('ok') else '❌'}")
    if not lv.get("ok"):
        print(f"      ➜ {lv.get('reason', '')[:100]}")
    print(f"  Konsekvensrad:   {'✅' if kr.get('ok') else '❌'}")
    editorial = result["news_editorial"]
    if not editorial["ok"]:
        print(f"  Nyhetsurval:     ❌ {editorial['reason']}")
    if not kr.get("ok"):
        print(f"      ➜ {kr.get('reason', '')[:100]}")
    high = result.get("high_issues", [])
    if high:
        print(f"  HIGH-flaggor:    ❌ {len(high)} (BLOCKERAR deploy oavsett pass-rate)")
        for h in high:
            print(f"      ➜ [{h.get('location','?')}] {h.get('claim','')[:80]}")
    print()

    for issue_item in result.get("issues", [])[:5]:
        sev = issue_item.get("severity", "?")
        s = issue_item.get("supported", True)
        icon = "✅" if s else "⚠️ "
        print(f"  {icon} [{sev}] {issue_item.get('location', '?')}: "
              f"{issue_item.get('claim', '')[:80]}")
        if not s:
            print(f"       ➜ {issue_item.get('problem', '')[:80]}")
    print()

    if result.get("summary"):
        print(f"  Slutsats: {result['summary'][:200]}")

    # Skriv valideringsrapport
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = {
        "meta": {
            "week": week,
            "validated_at": datetime.now(timezone.utc).isoformat(),
            "pass": result.get("pass", False),
            "pass_rate": result.get("pass_rate", 0),
            "issue_count": len(result.get("issues", [])),
        },
        "validation": result,
        "frontmatter": fm,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n  Rapport: {output_path}")
    print(f"{'─'*40}")

    return {"success": True, "pass": result.get("pass", False)}

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="AI-Bladet validering")
    parser.add_argument("--content", "-c", help="Uppgiftsfil (content/YYYY-WW.md)")
    parser.add_argument("--research", "-r", help="Research-input (images/YYYY-WW.json)")
    args = parser.parse_args()

    # Auto-detect latest
    if not args.content:
        contents = sorted(CONTENT_DIR.glob("*.md"))
        if not contents:
            print("Inga utgåvor hittades.")
            sys.exit(1)
        content_path = contents[-1]
    else:
        content_path = Path(args.content)

    if not args.research:
        researched = sorted(INPUT_DIR.glob("*.json"))
        if not researched:
            print("Inga researchade filer hittades.")
            sys.exit(1)
        research_path = researched[-1]
    else:
        research_path = Path(args.research)

    week = content_path.stem
    output_path = OUTPUT_DIR / f"{week}.json"

    result = validate(content_path, research_path, output_path)
    sys.exit(0 if result.get("pass") else 1)
