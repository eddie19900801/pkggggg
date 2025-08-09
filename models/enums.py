# enums.py

from enum import Enum, auto

class PlayerStatus(Enum):
    UNKNOWN = auto()
    FOLDED = auto()         # 弃牌
    IN_HAND = auto()        # 仍在池中
    ALL_IN = auto()

class SeatPosition(Enum):
    UNKNOWN = auto()
    BUTTON = auto()
    SMALL_BLIND = auto()
    BIG_BLIND = auto()
    EARLY = auto()
    MIDDLE = auto()
    LATE = auto()

class GameRound(Enum):
    PREFLOP = auto()
    FLOP = auto()
    TURN = auto()
    RIVER = auto()
    SHOWDOWN = auto()

class ActionType(Enum):
    FOLD = auto()
    CALL = auto()
    CHECK = auto()
    BET = auto()
    RAISE = auto()
    ALL_IN = auto()
