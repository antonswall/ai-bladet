import re
from urllib.parse import urlsplit


TECHNICAL_HEADLINE = re.compile(
    r"\b(?:gguf|wmma|quant(?:ized|ization)|b\d{4,}|(?:PR|pull request)\s*#?\d+)\b"
    r"|\b(?=[0-9a-f]{7,40}\b)(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]+",
    re.IGNORECASE,
)
TECHNICAL_TUTORIAL = re.compile(
    r"\btaking trainium\d* to the track\b|\bhow to (?:run|install|fine-tune|benchmark)\b"
    r"|\b(?:release notes|changelog)\b",
    re.IGNORECASE,
)


def repo_candidate(candidate: dict) -> bool:
    source = candidate.get("source_id", "")
    if source == "hf-models" or source.startswith("github-"):
        return True
    url = candidate.get("url", "")
    if isinstance(url, list):
        url = url[0] if url else ""
    try:
        parsed = urlsplit(url or "")
    except ValueError:
        return False
    host = parsed.hostname
    if host in {"github.com", "www.github.com"}:
        return True
    if host not in {"huggingface.co", "www.huggingface.co"}:
        return False
    parts = parsed.path.strip("/").split("/")
    return len(parts) >= 2 and parts[0] not in {"blog", "papers"}


def brief_only(candidate: dict, rating: dict) -> bool:
    title = candidate.get("title", "")
    return (
        repo_candidate(candidate)
        or rating.get("coverage") == "brief"
        or rating.get("category") == "Verktyg"
        or bool(TECHNICAL_HEADLINE.search(title) or TECHNICAL_TUTORIAL.search(title))
    )


def has_evidence(story: dict) -> bool:
    facts = (story.get("fact_brief") or {}).get("key_facts")
    return bool(
        story.get("brief_success") and isinstance(facts, list)
        and any(isinstance(fact, str) and fact.strip() for fact in facts)
    )
