"""Looks for the game overlay.

``classic`` is the original arcade look and changes nothing.  Any other theme is
layered on top of the classic page: a stylesheet (``theme_<name>.css`` next to
this file, or the one its ``css`` entry names) that overrides the classic rules, plus a small object of values that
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


# 發光板手繪風：whiteboard 是白色發光白板配白板筆，neonboard 是黑色發光板配螢光筆。
# 兩套共用 theme_board.css，只差一組顏色；手繪外框是程式產生的小圖（見 _board_frames）。
_BOARD_FONTS = "https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@700&family=Patrick+Hand&display=swap"
_BOARD_FONT = "'Patrick Hand', 'LXGW WenKai TC', 'Microsoft JhengHei UI', sans-serif"
_BOARDS = {
    "whiteboard": {
        "board": "#FDFEFF", "soft": "#EAF2FB", "ink": "#16233F", "muted": "#5A6A88",
        "teal": "#0F9F86", "orange": "#E8820C", "violet": "#7A4FD6", "red": "#D8345F", "blue": "#1F7FD0",
        "glow": "rgba(150, 210, 255, 0.9)", "tint": "16%", "table": 0xF3F8FE,
        "wheel": ["#CDEFE8", "#E2D8F8", "#FBE3C4", "#D3E6F8", "#F8D5DF", "#E6EDF5", "#D9F1D4", "#F3E9BF"],
    },
    "neonboard": {
        "board": "#07090D", "soft": "#10151C", "ink": "#EAFFF8", "muted": "#A9C7C0",
        "teal": "#5FF5CF", "orange": "#FFB347", "violet": "#D08CFF", "red": "#FF6F91", "blue": "#6FC3FF",
        "glow": "rgba(95, 245, 207, 0.45)", "tint": "22%", "table": 0x07090D,
        "wheel": ["#10332C", "#2A1B3D", "#3A2A10", "#12283A", "#3A1622", "#1B222B", "#18301A", "#33300F"],
    },
}
_FRAME_LINES = ("ink", "teal", "orange", "violet", "red", "blue", "muted")


def _board_frame(line: str, fill: str) -> str:
    """一個手繪的圓角框（九宮格用，邊可以重複接起來）：一筆微微起伏的粗線，裡面再一筆沒對齊的細線。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">'
        f'<path d="M30 8 C45 5.5 75 10.5 90 8 Q111 8 112 30 C114.5 45 109.5 75 112 90 Q112 112 90 112 C75 114.5 45 109.5 30 112 Q8 112 8 90 C5.5 75 10.5 45 8 30 Q8 8 30 8 Z" fill="{fill}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
        f'<path d="M30 14.5 C45 16.5 75 12.5 90 14.5 Q105 15 105.5 30 C103.5 45 107.5 75 105.5 90 Q105 105 90 105.5 C75 103.5 45 107.5 30 105.5 Q15 105 14.5 90 C16.5 75 12.5 45 14.5 30 Q15 15 30 14.5 Z" fill="none" stroke="{line}" stroke-width="1.6" stroke-opacity="0.45"/>'
        "</svg>"
    )
    return "url(\"data:image/svg+xml," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E").replace('"', "'") + "\")"


def _board_head(look: dict) -> str:
    rows = [f"  --b-{key}: {look[key]};" for key in ("board", "soft", "ink", "muted", "teal", "orange", "violet", "red", "blue", "glow", "tint")]
    rows += [f"  --f-{name}: {_board_frame(look[name], look['board'])};" for name in _FRAME_LINES]
    rows.append(f"  --b-font: {_BOARD_FONT};")
    return ":root {\n" + "\n".join(rows) + "\n}\n"


def _board_values(look: dict) -> dict:
    ink, board = look["ink"], look["board"]
    side = lambda fill, mark, bottom: {"fill": fill, "ring": ink, "dash": ink, "ink": ink, "mark": mark,
                                       "markFont": f"700 150px {_BOARD_FONT}", "top": "", "bottom": bottom}
    return {
        "vfxGold": [look["orange"], look["teal"], look["violet"], look["blue"]],
        "vfxMixed": [look["orange"], look["teal"], look["violet"], look["blue"], look["red"]],
        "slotSymbols": {"7": "7", "7️⃣": "7", "BAR": "BAR", "BELL": "🔔", "CHERRY": "🍒", "LEMON": "🍋"},
        "wheelColors": look["wheel"],
        "wheelStroke": ink,
        "wheelLabel": ink,
        "wheelLabelStroke": board,
        "tableColor": look["table"],
        "dieFace": board,
        "dieRim": ink,
        "dieInner": "rgba(0,0,0,0)",
        "diePip": ink,
        "diePipAccent": look["red"],
        "dieEdge": look["table"],
        "coin": {"heads": side(look["wheel"][2], "正", "正面"), "tails": side(look["wheel"][0], "反", "反面")},
        "coinEdge": look["table"],
        "labels": {".slot-title": "三格連線", ".gashapon-sign": "扭蛋", ".card-back-brand": "抽卡", ".dispense-label": "出口"},
        "plainCaptions": ".game-float-bubble, .gamble-res-badge, .ten-pull-header, .rarity-badge, .slot-jackpot-badge, .toy-rarity-badge",
        # 這些字再抄一份到 data-rune，樣式表用裝飾字型把它畫在旁邊（頁面有那套字型才顯示，見 theme_board.css）
        "runes": ".card-name-title, .bwei-title, .toy-title-text, .slot-title, .gashapon-sign, .card-back-brand, .ten-pull-header",
        "runeFont": "Lami Elf",
    }


for _name, _look in _BOARDS.items():
    THEMES[_name] = {"fonts": _BOARD_FONTS, "css": "theme_board.css", "head": _board_head(_look), "values": _board_values(_look)}

# 主題要做、但不屬於任何一款遊戲的事：換固定字樣、拿掉字幕開頭的表情符號。
_EXTRAS = """<script>
(() => {
  const TH = window.STREAM_OVERLAY_THEME || {};
  for (const [selector, text] of Object.entries(TH.labels || {}))
    document.querySelectorAll(selector).forEach((el) => { el.textContent = text; });
  // 裝飾字：頁面有載入那套字型才做。把字抄到 data-rune（只留中文字），由樣式表畫出來
  const runeFont = TH.runeFont && [...document.fonts].some((f) => f.family.replace(/["']/g, "") === TH.runeFont);
  if (runeFont) document.documentElement.classList.add("has-runes");
  const runes = () => {
    if (!runeFont || !TH.runes) return;
    document.querySelectorAll(TH.runes).forEach((el) => {
      const text = (el.textContent.match(/[\u4e00-\u9fff]/g) || []).slice(0, 8).join("");
      if (el.dataset.rune !== text) el.dataset.rune = text;
    });
  };
  if (!TH.plainCaptions && !runeFont) return;
  const decoration = /^[\\s\\p{Extended_Pictographic}\\uFE0F\\u2726\\u2605]+|[\\s\\u2726\\u2605]+$/gu;
  const clean = (el) => {
    const text = el.textContent, plain = text.replace(decoration, "");
    if (plain !== text) el.textContent = plain;
  };
  const sweep = () => { if (TH.plainCaptions) document.querySelectorAll(TH.plainCaptions).forEach(clean); runes(); };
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
    css = spec.get("head", "") + (_HERE / spec.get("css", f"theme_{theme}.css")).read_text(encoding="utf-8")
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
