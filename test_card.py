import unittest
from unittest.mock import patch
from card import parse, render, load, asset

HTML = """
<div class="playerAvatarAutoSizeInner">
<div class="profile_avatar_frame"><picture><img src="https://shared.fastly.steamstatic.com/f.png"></picture></div>
<picture><img srcset="https://avatars.fastly.steamstatic.com/test_full.jpg"></picture></div></div>
<span class="friendPlayerLevelNum">32</span>
<span>Games</span>&nbsp; <span class="profile_count_link_total"> 123 </span>
<div class="value">1,234</div>
<div class="label">Achievements</div>
<div class="value">50%</div><div class="label">Avg. Game Completion Rate</div>
"""

class TestCard(unittest.TestCase):
    def test_stats(self):
        self.assertEqual(parse(HTML)[0], ("32","123","1,234","50%"))

    def test_frame(self):
        stats,avatar,frame=parse(HTML)
        self.assertTrue(frame.endswith("/f.png"))
        self.assertTrue(avatar.endswith("_full.jpg"))
        self.assertEqual(render(stats,"a","b").count("<image "),2)
        self.assertEqual(render(stats,"a",None).count("<image "),1)

    def test_missing_showcase(self):
        with self.assertRaises(ValueError):
            parse(HTML.replace("Achievements","Other"))

    def test_reject_external(self):
        with self.assertRaises(ValueError):
            asset("https://steamstatic.com.example.org/a")

    def test_embedded(self):
        with patch("card.download",side_effect=[HTML.encode(),b"\xff\xd8\xff",b"\x89PNG\r\n\x1a\n"]):
            svg=load("12345678901234567")
            self.assertIn("data:image/jpeg;base64,",svg)
            self.assertIn("data:image/png;base64,",svg)
            self.assertNotIn("https://",svg)
            self.assertNotIn("hours",svg)
