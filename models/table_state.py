# table_state.py

from typing import List, Dict, Tuple, Optional
from models.player import Player
from models.enums import GameRound, SeatPosition

class TableState:
    def __init__(self):
        self.players: Dict[int, Player] = {}         # seat_id → Player
        self.community_cards: List[str] = []         # 公共牌 ["As", "Td", "9h"]
        self.pot: float = 0.0                        # 当前底池大小
        self.round: GameRound = GameRound.PREFLOP    # 当前轮次
        self.button_seat: Optional[int] = None       # 按钮位 seat_id

    def add_player(self, seat_id: int, player: Player):
        self.players[seat_id] = player

    def get_player(self, seat_id: int) -> Optional[Player]:
        return self.players.get(seat_id)

    def update_button(self, seat_id: int):
        self.button_seat = seat_id
        if seat_id in self.players:
            self.players[seat_id].position = SeatPosition.BUTTON

    def set_community_cards(self, cards: List[str]):
        self.community_cards = cards[:5]

    def set_pot(self, amount: float):
        self.pot = amount

    def set_round(self, round_name: GameRound):
        self.round = round_name

    def get_alive_players(self) -> List[Player]:
        return [p for p in self.players.values() if p.status.name != "FOLDED"]

    def get_players_sorted_by_seat(self) -> List[Player]:
        return [self.players[sid] for sid in sorted(self.players.keys())]

    def to_dict(self):
        return {
            "round": self.round.name,
            "pot": self.pot,
            "community_cards": self.community_cards,
            "button_seat": self.button_seat,
            "players": [p.to_dict() for p in self.get_players_sorted_by_seat()]
        }

    def __repr__(self):
        lines = [
            f"--- TableState ---",
            f"Round: {self.round.name}, Pot: {self.pot}, Community Cards: {self.community_cards}",
            f"Button at seat {self.button_seat}",
        ]
        for p in self.get_players_sorted_by_seat():
            lines.append(str(p))
        return "\n".join(lines)
