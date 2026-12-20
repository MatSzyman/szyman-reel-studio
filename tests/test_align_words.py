import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.audio import align_words


class TranscriptTests(unittest.TestCase):
    def test_accents_and_display_spelling(self):
        text = "Łódź, CAFÉ Müller! niño français cafe\u0301 O’Neill"
        tokens = align_words.prepare_transcript({'lines': [{'text': text}]})
        self.assertEqual([t for _, t, _ in tokens], text.split())
        self.assertEqual([words for _, _, words in tokens], [
            ['lodz'], ['cafe'], ['muller'], ['nino'], ['francais'], ['cafe'], ["o'neill"],
        ])

    def test_spoken_overrides_keep_one_token_per_display_word(self):
        tokens = align_words.prepare_transcript({
            'lines': [{'spk': 'A', 'text': '240, IT!'}, {'text': '🚀'}],
            'spoken': {'240': 'dwieście czterdzieści', 'it': 'ai ti', '🚀': 'rakieta'},
        })
        self.assertEqual(tokens, [
            ('A', '240,', ['dwiescie', 'czterdziesci']),
            ('A', 'IT!', ['ai', 'ti']),
            ('', '🚀', ['rakieta']),
        ])

    def test_empty_or_invalid_pronunciation(self):
        for value in ['', '123', None, "'"]:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, '240'):
                align_words.prepare_transcript({'lines': [{'text': '240'}], 'spoken': {'240': value}})

    def test_empty_transcript(self):
        with self.assertRaisesRegex(ValueError, 'Brak słów'):
            align_words.prepare_transcript({'lines': [{'text': '  '}]})

    def test_cli_reports_all_missing_tokens_before_loading_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            src = Path(directory) / 'lines.json'
            dst = Path(directory) / 'out.json'
            src.write_text(json.dumps({'lines': [{'text': 'Mam 240 klatek — 2026 🚀 240'}]}), encoding='utf-8')
            result = subprocess.run(
                [sys.executable, '-S', align_words.__file__, 'missing.wav', src, dst],
                capture_output=True, encoding='utf-8',
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('"240", "—", "2026", "🚀"', result.stderr)
            self.assertEqual(result.stderr.count('"240"'), 1)
            self.assertIn('spoken', result.stderr)
            self.assertNotIn('Traceback', result.stderr)
            self.assertFalse(dst.exists())
