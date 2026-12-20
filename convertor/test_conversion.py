"""Run with python -B convertor/test_conversion.py (requires Node.js)."""
import json
from pathlib import Path
import subprocess
import unittest

from convertor import convert_text, PINYIN, SUPPORTED


class ConversionTests(unittest.TestCase):
    def test_offline_and_web(self):
        cases = [
            ("\ufeff龙行龘龘\r\n靐鱻𠮷🙂", "龙行【da2】【da2】\n【bing4】【xian1】【ji2】?", 5, 1),
            ("　中文\tABC\r", "  中文    ABC\n", 0, 0),
            ("字" * 30000, "字" * 30000, 0, 0),
            ("字" * 29999 + "龘", "字" * 29999 + "【da2】", 1, 0),
        ]
        script = """
const fs = require('fs'), vm = require('vm');
const convert = vm.runInNewContext(['glyphs.js', 'convert.js'].map(
    f => fs.readFileSync(f, 'utf8')).join('\\n') + '\\nconvertTextToPRT');
const results = JSON.parse(fs.readFileSync(0, 'utf8')).map(t => convert(t, 'a.b.TXT'));
process.stdout.write(JSON.stringify(results));
"""
        web = subprocess.check_output(
            ["node", "-e", script], cwd=Path(__file__).parent / "pocketReaderConverter",
            input=json.dumps([case[0] for case in cases]).encode())
        results = json.loads(web)
        self.assertEqual(len(results), len(cases))
        for (source, expected, replaced, unknown), result in zip(cases, results):
            parts, count, missing = convert_text(source)
            self.assertEqual("".join(map("".join, parts)), expected)
            self.assertEqual((count, missing), (replaced, unknown))
            self.assertEqual((result["replaced"], result["unknown"]), (count, missing))
            self.assertEqual([json.loads(f["content"])["text"] for f in result["files"]], parts)
            self.assertTrue(all(0 < len(p) <= 30000 for p in parts))
        self.assertEqual(parts[-1], list("【da2】"))

    def test_glyphs(self):
        self.assertTrue(SUPPORTED.isdisjoint(PINYIN))
        self.assertTrue(all(set(token) <= SUPPORTED for token in PINYIN.values()))
        with self.assertRaises(ValueError):
            convert_text("")


if __name__ == "__main__":
    unittest.main()
