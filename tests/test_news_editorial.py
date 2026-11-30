import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))
import score
import validate
import write


def test_repo_only_candidates_are_excluded_before_scoring():
    hf_repo = {'source_id': 'hf-models', 'title': 'Ny modell: nandai-org/Inkling-2-Mini-GGUF'}
    github_release = {'url': 'https://github.com/ggml-org/llama.cpp/releases/tag/b12840', 'title': 'b12840'}
    lab_news = {'title': 'Google presents and releases a new Gemini model', 'url': 'https://blog.google/ai/new-model/'}
    assert score.pre_filter([hf_repo, github_release, lab_news]) == [lab_news]


def test_investment_and_workforce_news_survive_release_heavy_scoring():
    releases = [{'title': f'Gemini model released {index}'} for index in range(100)]
    public_news = [
        {'title': 'AI investment forecasts flatten as data center spending slows'},
        {'title': 'Swedish schools change their AI policy'},
    ]
    selected = score.prioritize_scoring_candidates(releases + public_news)
    assert all(item in selected for item in public_news)


def test_scoring_treats_a_hardware_tutorial_as_brief_even_with_top_marks():
    rating = {'news_value': 10, 'lead_potential': 5, 'category': 'Modeller', 'model_release': True,
              'release_status': 'released', 'coverage': 'article', 'id': 0}
    tutorial = {'title': 'Taking Trainium3 to the Track: Generating Videos with LTX-2.5'}
    model = {'title': 'Google launches a new Gemini model for everyone'}
    raw = json.dumps({'scores': [rating]})
    assert score.parse_scores(raw, [tutorial], 0)[0]['coverage'] == 'brief'
    assert score.parse_scores(raw, [model], 0)[0]['coverage'] == 'article'


def test_writer_omits_failed_research_and_marks_technical_briefs(tmp_path):
    input_path = tmp_path / '2026-48.json'
    input_path.write_text(json.dumps({'meta': {'week': '2026-48'}, 'stories': [
        {'title': 'TUNN RUBRIK', 'brief_success': False, 'fact_brief': {'summary': 'Kunde inte extrahera text'}},
        {'title': 'Taking Trainium3 to the Track: Generating Videos with LTX-2.5', 'brief_success': True,
         'url': 'https://example.com/tutorial', 'fact_brief': {'key_facts': ['A real finding']}},
        {'title': 'Nytt beslut om AI i skolan', 'brief_success': True,
         'url': 'https://example.com/decision', 'fact_brief': {'source_date': '2026-11-24', 'key_facts': ['School board voted']}},
    ]}), encoding='utf-8')
    with patch.object(write, 'sonnet_call', return_value=None) as writer:
        write.write_issue(input_path, tmp_path / '2026-48.md')
    prompt, system = writer.call_args.args
    assert 'TUNN RUBRIK' not in prompt
    assert 'BARA NOTIS' in prompt
    assert '2026-11-24' in prompt
    assert 'https://example.com/decision' in prompt
    assert '  - segment: "verktyg"' not in prompt
    assert 'VECKANS VERKTYG' not in system


def test_news_validation_rejects_brief_source_and_sends_entire_body():
    brief = {'title': 'Test av en nischprodukt', 'brief_success': True, 'url': 'https://example.com/tool',
             'ai_score': {'coverage': 'brief'}, 'source_id': 'sample', 'fact_brief': {'key_facts': ['Testdata']}}
    news = {'title': 'Svenska skolor får en ny AI-policy', 'brief_success': True, 'url': 'https://example.com/news',
            'ai_score': {'coverage': 'article'}, 'source_id': 'sample',
            'fact_brief': {'source_date': '2026-11-25', 'key_facts': ['Nytt beslut']}}
    issue = {'body': '', 'frontmatter': {'edition_format': 'news', 'date': '2026-11-29',
             'lead': {'headline': 'Svenska skolor får en ny AI-policy', 'source_url': news['url']},
             'stories': [{'headline': 'En nischprodukt blir bättre', 'source_url': brief['url'],
                          'body': 'Text ' * 160 + '\n\nVad betyder det för dig: Sista meningen.'}]}}
    with patch.object(validate, 'llm_call', return_value='{"overall":"PASS","pass_rate":1,"issues":[],"summary":"OK"}') as checker, \
         patch.object(validate, '_check_urls', return_value={'valid': 1, 'invalid': 0, 'total': 1}):
        result = validate.validate_issue(issue, [news, brief])
    assert not result['pass']
    assert not result['news_editorial']['ok']
    assert 'Sista meningen.' in checker.call_args.args[0]
    assert 'En nischprodukt blir bättre' in result['news_editorial']['reason']


def test_news_validation_checks_real_lead_and_articles_in_week():
    records = [
        {'url': f'https://example.com/{index}', 'brief_success': True, 'source_id': f'outlet-{index}',
         'fact_brief': {'source_date': '2026-11-23', 'key_facts': ['Ett belagt beslut']}}
        for index in range(3)
    ]
    lead = {'headline': 'AI har blivit en valfråga', 'source_url': records[1]['url']}
    story = {'headline': 'Skolor i Sverige inför AI-regler', 'source_url': records[2]['url'],
             'body': 'Text ' * 160 + '\n\nVad betyder det för dig: En belagd följd.'}
    issue = {'body': '', 'frontmatter': {'edition_format': 'news', 'date': '2026-11-29',
             'lead': lead, 'stories': [story]}}
    with patch.object(validate, 'llm_call', return_value='{"overall":"PASS","pass_rate":1,"issues":[]}'), \
         patch.object(validate, '_check_urls', return_value={'valid': 2, 'invalid': 0, 'total': 2}) as url_check:
        result = validate.validate_issue(issue, records)
        assert result['pass']
        assert url_check.call_args.args[0] == records[1:]
        records[2]['fact_brief']['source_date'] = '2026-11-30'
        assert not validate.validate_issue(issue, records)['pass']


def test_placeholder_brief_about_missing_body_is_removed():
    raw = '---\nbriefs:\n  - "Något hände men underlaget saknar brödtext."\n  - "En stad beslutade att införa nya regler."\n---\n'
    cleaned = write._drop_placeholder_briefs(raw)
    assert 'saknar brödtext' not in cleaned
    assert 'En stad beslutade' in cleaned


def test_research_ignores_reader_error_page():
    import research
    from unittest.mock import Mock

    reader = Mock(status_code=200, text='Title: Error\nWarning: This page maybe requiring CAPTCHA\n'
                  'Markdown Content:\n' + 'Access denied. ' * 25)
    with patch.object(research.requests, 'get', return_value=reader), \
         patch.object(research.trafilatura, 'fetch_url', return_value='healthy HTML'), \
         patch.object(research.trafilatura, 'extract', return_value='Full nyhetsartikel med belagda fakta.'):
        assert research.extract_text('https://example.com/news') == 'Full nyhetsartikel med belagda fakta.'


def test_research_retries_with_direct_article_when_reader_returned_navigation(tmp_path):
    import research

    candidate = {'title': 'AI i skolan', 'url': 'https://example.com/news', 'published': '2026-11-25T09:00:00Z'}
    input_path = tmp_path / '2026-48.json'
    input_path.write_text(json.dumps({'candidates': [candidate]}), encoding='utf-8')
    nav = 'Title: AI i skolan\nMarkdown Content:\n' + 'Meny. ' * 40
    direct = 'Beslutet innebär nya regler i skolan. ' * 10
    with patch.object(research, 'extract_text', return_value=nav), \
         patch.object(research.trafilatura, 'fetch_url', return_value='healthy HTML'), \
         patch.object(research.trafilatura, 'extract', return_value=direct), \
         patch.object(research, 'create_brief', side_effect=[None, {'key_facts': ['Nya regler.']}]):
        result = research.research(input_path, tmp_path / 'out.json', 1)
    assert result['brief_success'] == 1
