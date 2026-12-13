import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from storyboard import generate, parse_lyrics, split_phrases, to_csv, to_markdown, SAMPLE_LYRICS, SAMPLE_CHARACTER
from agent import handle_text

class TestSuccess(unittest.TestCase):
    def test_sample_eight_rows_character_in_every_prompt(self):
        rows, note = generate(SAMPLE_LYRICS, SAMPLE_CHARACTER, "武侠")
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(SAMPLE_CHARACTER in r["prompt"] for r in rows))
    def test_repeated_lyric_different_scene(self):
        rows, _ = generate(SAMPLE_LYRICS, SAMPLE_CHARACTER, "武侠")
        self.assertEqual(rows[0]["lyric"], rows[4]["lyric"])
        self.assertNotEqual(rows[0]["scene"], rows[4]["scene"])
    def test_exports(self):
        rows, _ = generate(SAMPLE_LYRICS, SAMPLE_CHARACTER)
        self.assertIn("夜色漫过青石巷", to_markdown(rows))
        self.assertEqual(to_csv(rows).count("\n"), 9)

class TestChangedInput(unittest.TestCase):
    def test_lrc_and_plain_and_preset(self):
        rows, _ = generate("[00:12.50]江水向东流\n plain line here", "a girl", "水彩动画", "9:16")
        self.assertEqual(rows[0]["time"], 12.5)
        self.assertIn("watercolor", rows[0]["prompt"])
        self.assertIn("9:16", rows[0]["prompt"])
    def test_phrase_split_long_line(self):
        self.assertGreater(len(split_phrases("这是一句超过八个字的歌词啊")), 1)
    def test_agent_handler_with_headers(self):
        out = handle_text("character: a girl in white\nstyle: DV记录片\n0.0 夜色漫过青石巷")
        self.assertIn("a girl in white", out)
        self.assertIn("DV handheld", out)

class TestFailure(unittest.TestCase):
    def test_empty_input_falls_back_to_sample(self):
        rows, note = generate("", "a girl")
        self.assertEqual(len(rows), 8)
        self.assertIn("备选", note)
    def test_unknown_preset_falls_back(self):
        rows, note = generate("0.0 夜色漫过青石巷", "", "不存在的风格")
        self.assertEqual(len(rows), 1)
        self.assertIn("武侠", note)
    def test_agent_empty_text_still_replies(self):
        self.assertIn("分镜表", handle_text(""))

if __name__ == "__main__":
    unittest.main(verbosity=2)
