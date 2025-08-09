# ui/ui_canvas.py
from tkinter import Canvas, Frame
from typing import Callable, Dict, Set

from models.table_state import TableState
from models.enums import PlayerStatus

# 统一的牌面渲染与工具
from ui.card import draw_card, normalize_card
from ui.card_picker import CardPickerDialog

CARD_WIDTH = 40
CARD_HEIGHT = 60


class PokerVisionUI(Frame):
    """
    主视图控制器：
      - 调度渲染玩家、公牌、彩池
      - 支持点击公共牌弹出选择器并替换
    """
    def __init__(self, master):
        super().__init__(master)
        self.canvas = Canvas(self, bg="darkgreen")
        self.canvas.pack(fill="both", expand=True)

        self.table_state: TableState | None = None
        self._board_start_x = 500
        self._board_y = 300

        # （可选）外部注入：点击玩家的回调
        self._on_player_click: Callable | None = None

    # ===== 对外接口 =====
    def set_player_click_handler(self, handler: Callable):
        """注入点击玩家后的回调（例如打开手牌选择器）"""
        self._on_player_click = handler

    def sync_table_state(self, table_state: TableState):
        """将识别后的 TableState 同步渲染到画布"""
        self.table_state = table_state
        self.canvas.delete("all")

        self._draw_players()
        self._draw_community_cards()
        self._draw_pot()

    # ===== 渲染：玩家 =====
    def _draw_players(self):
        if not self.table_state:
            return

        for player in self.table_state.get_players_sorted_by_seat():
            x, y, w, h = player.bounding_box
            cx, cy = x + w // 2, y + h // 2

            # 玩家区域背景
            color = "#888" if player.status == PlayerStatus.FOLDED else "#2ecc71"
            tag = f"player_{player.seat_id}"
            self.canvas.create_rectangle(
                x, y, x + w, y + h, fill=color, outline="white", tags=(tag,)
            )

            # 玩家姓名
            name = player.name or f"Seat {player.seat_id}"
            self.canvas.create_text(
                cx, y + 15, text=name, fill="white", font=("Arial", 10, "bold"), tags=(tag,)
            )

            # 筹码
            if player.stack is None:
                stack_text = "--"
            else:
                stack_text = f"{player.stack:.1f} BB" if isinstance(player.stack, (int, float)) else str(player.stack)
            self.canvas.create_text(
                cx, y + 35, text=stack_text, fill="yellow", font=("Arial", 10), tags=(tag,)
            )

            # 状态
            status = player.status.name.replace("_", " ").title() if player.status else ""
            self.canvas.create_text(
                cx, y + 55, text=status, fill="white", font=("Arial", 9), tags=(tag,)
            )

            # 下注金额
            if player.bet:
                bet_text = f"Bet: {player.bet:.1f} BB" if isinstance(player.bet, (int, float)) else f"Bet: {player.bet}"
                self.canvas.create_text(
                    cx, y + h + 10, text=bet_text, fill="orange", font=("Arial", 9, "bold"), tags=(tag,)
                )

            # 手牌（使用 draw_card，♥♦ 自动红色）
            if player.hole_cards:
                for i, code in enumerate(player.hole_cards[:2]):
                    card_x = x + i * (CARD_WIDTH + 5)
                    card_y = y + h - 30
                    draw_card(
                        self.canvas, card_x, card_y, normalize_card(code),
                        tag=tag, width=CARD_WIDTH, height=CARD_HEIGHT
                    )

            # 位置标记：BTN / SB / BB
            pos = player.position.name if getattr(player, "position", None) else ""
            if player.seat_id == self.table_state.button_seat:
                self.canvas.create_text(cx, y - 10, text="BTN", fill="red", font=("Arial", 9, "bold"), tags=(tag,))
            elif pos == "SMALL_BLIND":
                self.canvas.create_text(cx, y - 10, text="SB", fill="blue", font=("Arial", 9, "bold"), tags=(tag,))
            elif pos == "BIG_BLIND":
                self.canvas.create_text(cx, y - 10, text="BB", fill="orange", font=("Arial", 9, "bold"), tags=(tag,))

            # （可选）玩家点击事件
            if self._on_player_click:
                self.canvas.tag_bind(tag, "<Button-1>", lambda e, p=player: self._on_player_click(p))

    # ===== 渲染：公共牌（可点选替换）=====
    def _draw_community_cards(self):
        if not self.table_state:
            return
        cards = self.table_state.community_cards or []

        start_x = self._board_start_x
        y = self._board_y
        for i, code in enumerate(cards[:5]):
            x = start_x + i * (CARD_WIDTH + 10)
            tag = f"board_card_{i}"
            draw_card(
                self.canvas, x, y, normalize_card(code),
                tag=tag, width=CARD_WIDTH, height=CARD_HEIGHT
            )
            # 绑定点击：打开 52 张牌选择器，选中后替换第 i 张
            self.canvas.tag_bind(tag, "<Button-1>", lambda e, idx=i: self._open_board_picker(idx))

    # ===== 渲染：彩池 =====
    def _draw_pot(self):
        if not self.table_state:
            return
        pot = self.table_state.pot  # 原样展示，避免把字符串转数值
        self.canvas.create_text(580, 280, text=f"Pot: {pot}", fill="gold", font=("Arial", 12, "bold"))

    # ===== 公共牌替换逻辑 =====
    def _open_board_picker(self, index: int):
        """点击某张公共牌时，弹出 52 张牌选择窗口；禁用已出现的牌避免重复。"""
        if not self.table_state:
            return

        # 收集已使用的牌（所有公共牌 + 所有玩家手牌）
        used: Set[str] = set(normalize_card(c) for c in (self.table_state.community_cards or []))
        for pl in self.table_state.get_players_sorted_by_seat():
            if pl.hole_cards:
                used.update(normalize_card(c) for c in pl.hole_cards if c)

        def on_pick(card_str: str):
            self._replace_board_card(index, card_str)

        CardPickerDialog(self.winfo_toplevel(), on_pick=on_pick, title=f"选择第 {index+1} 张公共牌", exclude=used)

    def _replace_board_card(self, index: int, card_str: str):
        """将第 index 张公共牌替换为 card_str，并重绘"""
        if not self.table_state:
            return
        cards = list(self.table_state.community_cards or [])
        while len(cards) <= index:
            cards.append("")
        cards[index] = normalize_card(card_str)
        self.table_state.community_cards = cards
        self.sync_table_state(self.table_state)
