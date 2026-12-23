"""Looks for the game overlay.

``classic`` is the original arcade look and changes nothing.  Any other theme is
layered on top of the classic page: a stylesheet (``theme_<name>.css`` next to
this file) that overrides the classic rules, plus a small object of values that
the page script reads for the things CSS cannot reach (WebGL materials, canvas
textures, SVG built at run time, fixed captions).
"""

from __future__ import annotations

import json
from pathlib import Path

_HERE = Path(__file__).parent

# 原型機 HUD：色票與字型取自「天芽風格組」A 組（墨藍黑底、薄荷主色、琥珀重點、紫為第二訊號色）。
_HUD_INK = "#0B121A"
_HUD_MINT = "#7FE3C8"
_HUD_AMBER = "#F2A93B"
_HUD_VIOLET = "#B79CF0"

THEMES: dict[str, dict] = {
    "hud": {
        "fonts": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700;800&family=Noto+Sans+TC:wght@700;900&display=swap",
        "values": {
            "vfxGold": [_HUD_AMBER, _HUD_MINT, "#EAF4F4", _HUD_VIOLET],
            "vfxMixed": [_HUD_AMBER, _HUD_MINT, _HUD_VIOLET, "#5BA9E6", "#EAF4F4"],
            # 拉霸：7 用等寬字；其他符號（含整合端直接送來的表情符號）照樣顯示，由樣式表染成單色
            "slotSymbols": {"7": "7", "7️⃣": "7", "BAR": "BAR", "BELL": "🔔", "CHERRY": "🍒", "LEMON": "🍋"},
            "wheelColors": ["#1E4A4A", "#3A2F5E", "#5A4420", "#1C2F3D", "#234A6B", "#5A2A40", "#2C3E4C", "#2F5238"],
            "wheelStroke": "rgba(127,227,200,0.6)",
            "wheelLabel": "#EAF4F4",
            "wheelLabelStroke": "rgba(11,18,26,0.85)",
            "tableColor": 0x03070B,
            "dieFace": "#1B2A36",
            "dieRim": "rgba(127,227,200,0.75)",
            "dieInner": "rgba(127,227,200,0.18)",
            "diePip": _HUD_MINT,
            "diePipAccent": _HUD_AMBER,
            "dieEdge": 0x2A3B47,
            "coin": {
                "heads": {"fill": _HUD_AMBER, "ring": "#FFD58A", "dash": "rgba(11,18,26,0.55)", "ink": _HUD_INK,
                          "mark": "T", "markFont": "900 150px 'JetBrains Mono', monospace",
                          "top": "T.I.A.N.Y.A.", "bottom": "HEADS // 正面"},
                "tails": {"fill": _HUD_MINT, "ring": "#C4F3E4", "dash": "rgba(11,18,26,0.55)", "ink": _HUD_INK,
                          "mark": "//", "markFont": "900 130px 'JetBrains Mono', monospace",
                          "top": "SIGNAL", "bottom": "TAILS // 反面"},
            },
            "coinEdge": 0x8A5A14,
            # 固定字樣：選擇器 → 文字
            "labels": {
                ".slot-title": "CORE SYNC // 三軸同步",
                ".gashapon-sign": "CAPSULE",
                ".card-back-brand": "T.I.A.N.Y.A.",
                ".dispense-label": "OUT",
            },
            # 這些字幕開頭的表情符號拿掉（等寬字的介面裡會很突兀）
            "plainCaptions": ".game-float-bubble, .gamble-res-badge, .ten-pull-header, .rarity-badge, .slot-jackpot-badge, .toy-rarity-badge",
        },
    },
}

# 主題要做、但不屬於任何一款遊戲的事：換固定字樣、拿掉字幕開頭的表情符號。
_EXTRAS = """<script>
(() => {
  const TH = window.STREAM_OVERLAY_THEME || {};
  for (const [selector, text] of Object.entries(TH.labels || {}))
    document.querySelectorAll(selector).forEach((el) => { el.textContent = text; });
  if (!TH.plainCaptions) return;
  const decoration = /^[\\s\\p{Extended_Pictographic}\\uFE0F\\u2726\\u2605]+|[\\s\\u2726\\u2605]+$/gu;
  const clean = (el) => {
    const text = el.textContent, plain = text.replace(decoration, "");
    if (plain !== text) el.textContent = plain;
  };
  const sweep = () => document.querySelectorAll(TH.plainCaptions).forEach(clean);
  new MutationObserver(sweep).observe(document.body, { childList: true, subtree: true, characterData: true });
  sweep();
})();
</script>"""


def theme_names() -> list[str]:
    return ["classic", *THEMES]


def apply_theme(html: str, theme: str = "classic") -> str:
    """Layer ``theme`` over a classic overlay page.  ``classic`` returns the page untouched."""
    if theme in ("", "classic"):
        return html
    if theme not in THEMES:
        raise ValueError(f"unknown overlay theme {theme!r}; choose one of {theme_names()}")
    spec = THEMES[theme]
    css = (_HERE / f"theme_{theme}.css").read_text(encoding="utf-8")
    fonts = f'<link rel="stylesheet" href="{spec["fonts"]}">\n' if spec.get("fonts") else ""
    values = json.dumps(spec["values"], ensure_ascii=False).replace("</", "<\\/")
    head = f'{fonts}<style id="overlay-theme" data-theme="{theme}">\n{css}\n</style>\n</head>'
    setup = f"<script>window.STREAM_OVERLAY_THEME = {values};</script>\n"
    for needle in ("</head>", "<script", "</body>"):
        if needle not in html:
            raise ValueError(f"overlay page has no {needle}; cannot apply a theme")
    html = html.replace("</head>", head, 1)
    first_script = html.index("<script", html.index("<body"))
    html = html[:first_script] + setup + html[first_script:]
    last_body = html.rindex("</body>")
    return html[:last_body] + _EXTRAS + "\n" + html[last_body:]
