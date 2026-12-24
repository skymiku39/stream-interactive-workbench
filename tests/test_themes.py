"""主題：classic 不變、hud 疊得上去、主題裡寫的選擇器在頁面上都找得到。"""
import re
import unittest

from stream_interactive import render_game_overlay_html
from stream_interactive.themes import THEMES, apply_theme, theme_names


class ThemeTest(unittest.TestCase):
    def test_classic_is_the_default_and_adds_nothing(self):
        page = render_game_overlay_html(mode="all")
        self.assertEqual(page, render_game_overlay_html(mode="all", theme="classic"))
        self.assertNotIn("overlay-theme", page)
        self.assertNotIn("window.STREAM_OVERLAY_THEME =", page)

    def test_hud_layers_style_and_values_before_the_page_script(self):
        page = render_game_overlay_html(mode="all", theme="hud")
        self.assertIn('<style id="overlay-theme" data-theme="hud">', page)
        self.assertLess(page.index("window.STREAM_OVERLAY_THEME ="), page.index("const TH = window.STREAM_OVERLAY_THEME"))
        self.assertLess(page.index('id="overlay-theme"'), page.index("</head>"))

    def test_unknown_theme_is_refused(self):
        with self.assertRaises(ValueError):
            render_game_overlay_html(theme="nope")
        self.assertEqual(theme_names()[0], "classic")

    def test_label_selectors_exist_in_the_page(self):
        page = render_game_overlay_html(mode="all")
        for name, spec in THEMES.items():
            for selector in spec["values"].get("labels", {}):
                self.assertRegex(page, rf'class="[^"]*\b{re.escape(selector.lstrip("."))}\b', f"{name}: {selector}")

    def test_page_script_reads_every_theme_value(self):
        for name, spec in THEMES.items():
            page = render_game_overlay_html(mode="all", theme=name)
            for key in spec["values"]:
                self.assertIn(f"TH.{key}", page, f"{name}: {key}")

    def test_board_themes_share_one_stylesheet_and_differ_in_colours(self):
        white = render_game_overlay_html(mode="all", theme="whiteboard")
        neon = render_game_overlay_html(mode="all", theme="neonboard")
        for page, name, board in ((white, "whiteboard", "#FDFEFF"), (neon, "neonboard", "#07090D")):
            self.assertIn(f'<style id="overlay-theme" data-theme="{name}">', page)
            self.assertIn(f"--b-board: {board};", page)
            self.assertIn("--f-ink: url(\"data:image/svg+xml,", page)
            self.assertIn("border-image: var(--f-ink)", page)
        self.assertNotIn("--b-board", render_game_overlay_html(mode="all", theme="hud"))

    def test_rune_selectors_exist_in_the_page(self):
        page = render_game_overlay_html(mode="all")
        for name, spec in THEMES.items():
            for selector in filter(None, (s.strip() for s in spec["values"].get("runes", "").split(","))):
                self.assertRegex(page, rf'class="[^"]*\b{re.escape(selector.lstrip("."))}\b', f"{name}: {selector}")

    def test_a_page_without_head_is_refused(self):
        with self.assertRaises(ValueError):
            apply_theme("<p>no head</p>", "hud")


if __name__ == "__main__":
    unittest.main()
