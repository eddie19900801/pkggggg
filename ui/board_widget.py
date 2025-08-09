from tkinter import Canvas
from ui.card import draw_card

CARD_WIDTH = 40
CARD_HEIGHT = 60

class BoardWidget:
    def __init__(self, canvas: Canvas):
        self.canvas = canvas
        self.tag_board = "board_group"

    def draw(self, community_cards: list[str] | None, pot) -> None:
        self._draw_community_cards(community_cards or [])
        self.canvas.create_text(
            580, 280, text=f"Pot: {pot}",
            fill="gold", font=("Arial", 12, "bold"),
            tags=(self.tag_board,)
        )

    def _draw_community_cards(self, cards: list[str]) -> None:
        if not cards:
            return
        start_x, y = 500, 300
        for i, code in enumerate(cards[:5]):
            x = start_x + i * (CARD_WIDTH + 10)
            tag = f"{self.tag_board}_card_{i}"
            draw_card(self.canvas, x, y, code, tag=tag, width=CARD_WIDTH, height=CARD_HEIGHT)
