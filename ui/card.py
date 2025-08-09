# ui/card.py
from tkinter import Canvas

# 统一的牌面常量
RANKS = ["A", "K", "Q", "J", "10", "9", "8", "7", "6", "5", "4", "3", "2"]
SUITS = ["S","H", "C",  "D"]  # ♥ ♦ ♠ ♣
SUIT_SYMBOL = {"H": "♥", "D": "♦", "S": "♠", "C": "♣"}

def is_valid_card(code: str) -> bool:
    """校验 'AH' / '10D' 这类编码是否合法"""
    if not code:
        return False
    code = code.upper()
    # 兼容 'TH' 写法
    code = normalize_card(code)
    # rank 可能是 '10' 或单字母
    rank = code[:-1]
    suit = code[-1:]
    return rank in RANKS and suit in SUITS

def normalize_card(code: str) -> str:
    """把 'TH' 正规化为 '10H'；统一大写"""
    s = code.strip().upper()
    if len(s) == 2 and s[0] == "T":  # 'TH' → '10H'
        s = "10" + s[1]
    return s

def format_card_text(code: str) -> str:
    """'QH' → 'Q♥'；'10D' → '10♦'（仅文本）"""
    if not code:
        return ""
    c = normalize_card(code)
    rank, suit = c[:-1], c[-1]
    return f"{rank}{SUIT_SYMBOL.get(suit, suit)}"

def is_red_suit(code: str) -> bool:
    """红色花色（♥♦）"""
    if not code:
        return False
    c = normalize_card(code)
    return c.endswith("H") or c.endswith("D")

def draw_card(
    canvas: Canvas,
    x: int, y: int,
    code: str,
    tag: str | None = None,
    width: int = 40, height: int = 60,
):
    """在 Tkinter Canvas 上画一张牌（带红黑花色）"""
    c = normalize_card(code)
    text = format_card_text(c)
    fg = "red" if is_red_suit(c) else "black"
    tags = (tag,) if tag else None

    canvas.create_rectangle(
        x, y, x + width, y + height,
        fill="white", outline="black", tags=tags
    )
    canvas.create_text(
        x + width // 2, y + height // 2,
        text=text, fill=fg, font=("Arial", 11, "bold"),
        tags=tags
    )
