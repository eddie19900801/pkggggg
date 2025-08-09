from tkinter import Canvas
from models.enums import PlayerStatus
from ui.card import draw_card, normalize_card

CARD_WIDTH = 40
CARD_HEIGHT = 60

class PlayerWidget:
    def __init__(self, canvas: Canvas, player_model, is_button: bool = False):
        self.canvas = canvas
        self.player = player_model
        self.is_button = is_button
        self.tag = f"player_{self.player.seat_id}"

    def draw(self) -> str:
        p = self.player
        x, y, w, h = p.bounding_box
        cx = x + w // 2

        color = "#888" if p.status == PlayerStatus.FOLDED else "#2ecc71"
        self.canvas.create_rectangle(x, y, x + w, y + h, fill=color, outline="white", tags=(self.tag,))

        name = p.name or f"Seat {p.seat_id}"
        self.canvas.create_text(cx, y + 15, text=name, fill="white", font=("Arial", 10, "bold"), tags=(self.tag,))

        stack_text = "--" if p.stack is None else (f"{p.stack:.1f} BB" if isinstance(p.stack, (int, float)) else str(p.stack))
        self.canvas.create_text(cx, y + 35, text=stack_text, fill="yellow", font=("Arial", 10), tags=(self.tag,))

        status = p.status.name.replace("_", " ").title() if p.status else ""
        self.canvas.create_text(cx, y + 55, text=status, fill="white", font=("Arial", 9), tags=(self.tag,))

        if p.bet:
            bet_txt = f"Bet: {p.bet:.1f} BB" if isinstance(p.bet, (int, float)) else f"Bet: {p.bet}"
            self.canvas.create_text(cx, y + h + 10, text=bet_txt, fill="orange", font=("Arial", 9, "bold"), tags=(self.tag,))

        # 手牌（红/黑花色自动渲染）
        if p.hole_cards:
            for i, code in enumerate(p.hole_cards[:2]):
                card_x = x + i * (CARD_WIDTH + 5)
                card_y = y + h - 30
                draw_card(self.canvas, card_x, card_y, normalize_card(code), tag=self.tag,
                          width=CARD_WIDTH, height=CARD_HEIGHT)

        # 位置标记
        pos = p.position.name if getattr(p, "position", None) else ""
        if self.is_button:
            self.canvas.create_text(cx, y - 10, text="BTN", fill="red", font=("Arial", 9, "bold"), tags=(self.tag,))
        elif pos == "SMALL_BLIND":
            self.canvas.create_text(cx, y - 10, text="SB", fill="blue", font=("Arial", 9, "bold"), tags=(self.tag,))
        elif pos == "BIG_BLIND":
            self.canvas.create_text(cx, y - 10, text="BB", fill="orange", font=("Arial", 9, "bold"), tags=(self.tag,))
        return self.tag
