"""聲音：全部走同一個出口（限幅器），不能再有直接接到輸出端的。"""
import unittest

from stream_interactive import render_game_overlay_html


class SoundTest(unittest.TestCase):
    def setUp(self):
        page = render_game_overlay_html(mode="all")
        self.engine = page[page.index("class CinemaSoundEngine"):page.index("const rawSound = new CinemaSoundEngine()")]

    def test_only_the_shared_exit_reaches_the_destination(self):
        self.assertEqual(self.engine.count("this.ctx.destination"), 1)
        self.assertIn("trim.connect(this.ctx.destination)", self.engine)
        self.assertGreater(self.engine.count("connect(this.out())"), 8)

    def test_master_starts_as_null_so_the_proxy_cannot_fake_it(self):
        self.assertIn("this.master = null;", self.engine)

    def test_files_join_the_exit_only_when_safe(self):
        self.assertIn("createMediaElementSource(audio).connect(this.out())", self.engine)
        self.assertIn('sameOrigin && this.ctx && this.ctx.state === "running"', self.engine)


if __name__ == "__main__":
    unittest.main()
