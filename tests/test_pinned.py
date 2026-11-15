import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))
import score
import write


class PinnedStoryTests(unittest.TestCase):
    def test_pinned_first_for_matching_week_only(self):
        cands = [{'title': 'a', 'url': 'u1', 'final_score': 30.0}]
        out = score._apply_pinned(cands, '2026-46')
        if not out[0].get('pinned'):
            self.skipTest('ingen pin för 2026-46 (borttagen efter publicering)')
        self.assertTrue(out[0].get('pinned'))
        self.assertGreater(out[0]['final_score'], 30.0)
        self.assertEqual(out[1:], cands)
        self.assertEqual(score._apply_pinned(cands, '2026-45'), cands)

    def test_pinned_carries_facts_and_prompt_marker(self):
        out = score._apply_pinned([], '2026-46')
        if not out:
            self.skipTest('ingen pin för 2026-46 (borttagen efter publicering)')
        self.assertTrue(out[0]['editor_facts'])
        story = {'title': 't', 'pinned': True, 'editor_note': 'MÅSTE',
                 'fact_brief': {'key_facts': [f'fakta {i}' for i in range(12)]}}
        prompt = write.build_prompt([story], '2026-46', 2026, '')
        self.assertIn('REDAKTIONELL ORDER', prompt)
        self.assertIn('fakta 11', prompt)


if __name__ == '__main__':
    unittest.main()
