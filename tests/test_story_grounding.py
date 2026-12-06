import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))

import validate
import write


def test_writer_uses_only_each_articles_own_brief(tmp_path):
    stories = [
        {"title": "OECD:s prognos", "url": "https://example.com/oecd", "brief_success": True,
         "fact_brief": {"key_facts": ["OECD publicerade en prognos."]}},
        {"title": "Burnhams plan", "url": "https://example.com/burnham", "brief_success": False,
         "fact_brief": {"summary": "BURNHAM UTAN FAKTASTÖD"}},
    ]
    research_file = tmp_path / "2026-49.json"
    research_file.write_text(json.dumps({"meta": {"week": "2026-49"}, "stories": stories}))
    with patch.object(write, "sonnet_call", return_value=None) as writer:
        write.write_issue(research_file, tmp_path / "2026-49.md")
    prompt = writer.call_args.args[0]
    assert "BURNHAM UTAN FAKTASTÖD" not in prompt
    assert "artikelns egen brief" in prompt
    assert "OECD publicerade en prognos." in prompt


def test_validation_receives_used_briefs_even_after_first_ten(tmp_path):
    research_file = tmp_path / "research.json"
    records = [{
        "title": f"Nyhet {i}",
        "url": f"https://example.com/{i}",
        "brief_success": True,
        "fact_brief": {"key_facts": ["Bakgrund " * 1100, f"FAKTA-{i}"], "source_date": "2026-12-05"},
    } for i in range(15)]
    research_file.write_text(json.dumps({"stories": records}))
    issue = {"body": "", "frontmatter": {
        "edition_format": "news", "date": "2026-12-06",
        "lead": {"headline": "Huvudnyhet", "source_url": records[11]["url"]},
        "stories": [{"headline": "En annan nyhet", "source_url": records[14]["url"],
                     "body": "Text " * 155 + "\n\nVad betyder det för dig: Belagd text."}],
    }}
    with patch.object(validate, "parse_issue", return_value=issue), \
         patch.object(validate, "OUTPUT_DIR", tmp_path), \
         patch.object(validate, "_check_urls", return_value={"valid": 2, "invalid": 0, "total": 2}), \
         patch.object(validate, "llm_call", return_value='{"overall":"PASS","pass_rate":1,"issues":[]}') as checker:
        validate.validate(tmp_path / "2026-49.md", research_file, tmp_path / "report.json")

    evidence, claims = checker.call_args.args[0].split("UTGÅVA ATT VERIFIERA")
    assert "FAKTA-11" in evidence
    assert "FAKTA-14" in evidence
    assert "FAKTA-0" not in evidence
    assert records[11]["url"] in claims
    assert records[14]["url"] in claims
