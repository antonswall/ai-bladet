import json
import sys
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))

import images

BRANDED = "https://i.guim.co.uk/img/story.jpg?width=900&%6Fverlay-base64=logo&OVERLAY-ALIGN=left"
CLEAN = "https://i.guim.co.uk/img/story.jpg?width=900&fit=crop"


def test_branded_lead_uses_openverse_and_clean_og_credits_the_article(tmp_path, monkeypatch):
    source = tmp_path / "2026-49.json"
    target = tmp_path / "images.json"
    source.write_text(json.dumps({"stories": [
        {"url": "https://example.com/lead", "lead_potential": 5},
        {"url": "https://example.com/story", "source_label": "Publisher"},
    ]}))
    monkeypatch.setattr(images, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(images, "extract_og_image", Mock(side_effect=[BRANDED, CLEAN]))
    verify = Mock(return_value=True)
    monkeypatch.setattr(images, "verify_image", verify)
    generate = Mock(return_value=("https://example.com/ai.jpg", "AI"))
    monkeypatch.setattr(images, "generate_lead_image", generate)
    alternative = ("https://example.com/cc.jpg", "Foto · Fotograf / CC BY 4.0")
    monkeypatch.setattr(images, "search_openverse", Mock(return_value=alternative))

    images.find_images(source, target)

    lead, story = json.loads(target.read_text())["stories"]
    assert (lead["image_url"], lead["image_credit"]) == alternative
    assert (story["image_url"], story["image_credit"]) == (CLEAN, "Bild från källartikeln")
    generate.assert_not_called()
    verify.assert_called_once_with(CLEAN)


def test_excerpt_keeps_query_parameters_for_overlay_check():
    assert images.find_image_in_text(f"Bild: {BRANDED}") == BRANDED
    assert images.find_image_in_text(f"{CLEAN} ![Bild]({BRANDED})") == BRANDED


def test_image_redirect_to_overlay_is_rejected(monkeypatch):
    head = Mock(return_value=Mock(status_code=200, url=BRANDED, headers={"Content-Type": "image/jpeg"}))
    monkeypatch.setattr(images.requests, "head", head)
    assert not images.verify_image(CLEAN)


def test_validation_blocks_an_overlay_copied_into_the_issue(monkeypatch, tmp_path):
    import validate

    path = tmp_path / "2026-49.md"
    path.write_text(f'---\nlead:\n  image: "{BRANDED}"\n---\n', encoding="utf-8")
    research = tmp_path / "research.json"
    research.write_text('{"stories": []}')
    monkeypatch.setattr(validate, "llm_call", Mock(return_value='{"overall":"PASS","pass_rate":1,"issues":[]}'))
    monkeypatch.setattr(validate, "_check_urls", Mock(return_value={"valid": 1, "total": 1}))
    monkeypatch.setattr(validate, "_check_lead_sources", Mock(return_value=1))
    monkeypatch.setattr(validate, "_check_se_eu_angle", Mock(return_value={"found": True}))

    result = validate.validate(path, research, tmp_path / "report.json")

    assert not result["pass"]
    report = json.loads((tmp_path / "report.json").read_text())
    assert any("överlägg" in flag["problem"] for flag in report["validation"]["high_issues"])
