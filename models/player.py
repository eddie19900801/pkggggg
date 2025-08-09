# player.py

from typing import Optional, List, Tuple
from models.enums import PlayerStatus, SeatPosition

class Player:
    def __init__(self, seat_id: int, bounding_box: Tuple[int, int, int, int]):
        """
        seat_id: 编号（1~8）
        bounding_box: 玩家区域坐标（x, y, w, h）
        """
        self.seat_id = seat_id
        self.bounding_box = bounding_box  # 用于归属判断

        # 以下是识别或手动补全的数据
        self.name: Optional[str] = None
        self.stack: Optional[float] = None        # 当前筹码数
        self.bet: Optional[float] = 0             # 当前轮下注
        self.status: PlayerStatus = PlayerStatus.UNKNOWN
        self.position: SeatPosition = SeatPosition.UNKNOWN
        self.hole_cards: List[str] = []           # 手牌，如 ["As", "Kd"]
        self.has_card_back: bool = False          # 是否识别到卡背（表示未弃牌）

    def set_name(self, name: str):
        self.name = name.strip()

    def set_stack(self, stack: float):
        self.stack = stack

    def set_bet(self, amount: float):
        self.bet = amount

    def set_cards(self, cards: List[str]):
        if len(cards) == 2:
            self.hole_cards = cards

    def mark_folded(self):
        self.status = PlayerStatus.FOLDED

    def mark_in_hand(self):
        self.status = PlayerStatus.IN_HAND

    def mark_all_in(self):
        self.status = PlayerStatus.ALL_IN

    def to_dict(self):
        return {
            "seat_id": self.seat_id,
            "name": self.name,
            "stack": self.stack,
            "bet": self.bet,
            "status": self.status.name,
            "position": self.position.name,
            "hole_cards": self.hole_cards,
            "has_card_back": self.has_card_back,
            "bbox": self.bounding_box
        }

    def __repr__(self):
        return f"<Player#{self.seat_id} {self.name or '???'} | Stack: {self.stack} | Bet: {self.bet} | {self.status.name}>"
