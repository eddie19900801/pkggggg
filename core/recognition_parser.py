import math
from typing import Dict, Any, List, Tuple
from PIL import Image

from models.table_state import TableState
from models.player import Player
from models.enums import PlayerStatus, SeatPosition
from utils.ocr_reader import read_text_from_image

class RecognitionParser:
    def __init__(self, detection_data: Dict[str, Any], card_data: Dict[str, Any], image: Image.Image):
        self.detections = detection_data["predictions"]
        self.cards = card_data["predictions"]
        self.image = image
        self.table = TableState()
        self.seat_boxes: List[Tuple[int, Tuple[int, int, int, int]]] = []

    def parse(self) -> TableState:
        self._assign_seats()
        self._assign_player_attributes()
        self._assign_cards()
        self._assign_button_positions()
        self._assign_pot()  
        return self.table

    def _assign_seats(self):
        player_sits = [d for d in self.detections if d["class"] == "player_sit"]
        for i, det in enumerate(player_sits):
            bbox = self._bbox(det)
            seat_id = i + 1
            player = Player(seat_id=seat_id, bounding_box=bbox)
            self.table.add_player(seat_id, player)
            self.seat_boxes.append((seat_id, bbox))

    def _assign_player_attributes(self):
        for det in self.detections:
            cls = det["class"]
            center = (det["x"], det["y"])

            if cls in {"player_name", "player_bla", "player_bet", "back_card"}:
                seat_id = self._find_nearest_seat(center)
                player = self.table.get_player(seat_id)
                if not player:
                    continue

                if cls == "player_name":
                    name_bbox = self._bbox(det)
                    cropped = self.image.crop((
                        name_bbox[0],
                        name_bbox[1],
                        name_bbox[0] + name_bbox[2],
                        name_bbox[1] + name_bbox[3]
                    ))
                    text = read_text_from_image(cropped)
                    player.set_name(text)

                elif cls == "player_bla":
                    stack_bbox = self._bbox(det)
                    cropped = self.image.crop((
                        stack_bbox[0],
                        stack_bbox[1],
                        stack_bbox[0] + stack_bbox[2],
                        stack_bbox[1] + stack_bbox[3]
                    ))
                    text = read_text_from_image(cropped)
                    try:
                        value = float(text.replace('BB', '').strip())
                        player.set_stack(value)
                    except:
                        player.set_stack(None)  # 或设为 0

                # elif cls == "player_bet":
                #     # 找最近的玩家
                #     player = self.find_closest_player(det["x"], det["y"])
                #     if player:
                #         cropped = self.image.crop((
                #             det["x"],
                #             det["y"],
                #             det["x"] + det["width"],
                #             det["y"] + det["height"]
                #         ))
                #         text = read_text_from_image(cropped)
                #         try:
                #             value = float(text.replace("BB", "").strip())
                #             player.set_bet(value)
                #             print(f"[下注识别] 玩家 {player.seat_id} → {value} BB")
                #         except:
                #             print(f"[下注OCR失败] text={text}")
                #     else:
                #         print(f"[下注未匹配] 无法归属下注位置 ({det['x']}, {det['y']})")

                elif cls == "player_bet":
                    player = self.find_closest_player(det["x"], det["y"])
                    if player:
                        x1 = int(det["x"] - det["width"] / 2)
                        y1 = int(det["y"] - det["height"] / 2)
                        x2 = int(x1 + det["width"])
                        y2 = int(y1 + det["height"])
                        cropped = self.image.crop((x1, y1, x2, y2))

                        text = read_text_from_image(cropped)
                        raw = text  # 保留原始文本日志
                        text = text.replace("BB", "").replace("B", "").strip()
                        text = text.replace("I", "1").replace("l", "1").replace("|", "1")  # 容错替换

                        # ✅ 如果清洗后仍为空 → 设为 1
                        if not text:
                            value = 1.0
                            print(f"[下注识别] 玩家 {player.seat_id} → 默认 1 BB（原始: '{raw}'）")
                        else:
                            try:
                                value = float(text)
                            except Exception as e:
                                value = 1.0
                                print(f"[下注识别] 玩家 {player.seat_id} → OCR失败默认 1 BB（原始: '{raw}' 错误: {e}）")

                        player.set_bet(value)


                elif cls == "back_card":
                    player.has_card_back = True
                    player.mark_in_hand()

        # 未识别到卡背的玩家 → 默认弃牌
        for player in self.table.players.values():
            if not player.has_card_back:
                player.mark_folded()

    def _assign_cards(self):
        for card in self.cards:
            cx, cy = card["x"], card["y"]
            label = card["class"]

            # 检查卡牌是否在任何玩家框内
            in_player_box = False
            for seat_id, (x, y, w, h) in self.seat_boxes:
                if x <= cx <= x + w and y <= cy <= y + h:
                    in_player_box = True
                    player = self.table.get_player(seat_id)
                    if player and len(player.hole_cards) < 2:
                        player.hole_cards.append(label)
                    break

            if not in_player_box:
                self.table.community_cards.append(label)



    def _assign_button_positions(self):
        btn_det = next((d for d in self.detections if d["class"] == "d_btn"), None)
        if not btn_det:
            return

        btn_center = (btn_det["x"], btn_det["y"])
        btn_seat = self._find_nearest_seat(btn_center)
        self.table.update_button(btn_seat)

        # --- 顺时针排序座位（按相对于中心的角度） ---
        center_x = self.image.width / 2
        center_y = self.image.height / 2

        def angle_from_center(seat_box):
            _, (x, y, w, h) = seat_box
            cx, cy = x + w / 2, y + h / 2
            return (math.atan2(cy - center_y, cx - center_x) + 2 * math.pi) % (2 * math.pi)

        sorted_seat_boxes = sorted(self.seat_boxes, key=angle_from_center)

        # 提取 seat_id 顺时针顺序
        sorted_seat_ids = [seat_id for seat_id, _ in sorted_seat_boxes]

        # 找到 btn 在顺时针序列中的位置
        btn_idx = sorted_seat_ids.index(btn_seat)

        if len(sorted_seat_ids) >= 3:
            sb_seat = sorted_seat_ids[(btn_idx + 1) % len(sorted_seat_ids)]
            bb_seat = sorted_seat_ids[(btn_idx + 2) % len(sorted_seat_ids)]
            self.table.players[sb_seat].position = SeatPosition.SMALL_BLIND
            self.table.players[bb_seat].position = SeatPosition.BIG_BLIND

    def _assign_pot(self):
        pot_dets = [d for d in self.detections if d["class"] == "table_pot"]
        if not pot_dets:
            return

        # 默认取置信度最高的一个
        det = max(pot_dets, key=lambda d: d.get("confidence", 0))
        pot_bbox = self._bbox(det)
        cropped = self.image.crop((
            pot_bbox[0],
            pot_bbox[1],
            pot_bbox[0] + pot_bbox[2],
            pot_bbox[1] + pot_bbox[3]
        ))
        text = read_text_from_image(cropped)
        print(f"[底池] {text}")
        self.table.pot = text


    def _find_nearest_seat(self, point) -> int:
        px, py = point
        min_dist = float("inf")
        closest_seat = -1
        for seat_id, (x, y, w, h) in self.seat_boxes:
            cx, cy = x + w // 2, y + h // 2
            dist = math.hypot(cx - px, cy - py)
            if dist < min_dist:
                min_dist = dist
                closest_seat = seat_id
        return closest_seat

    def _bbox(self, det) -> Tuple[int, int, int, int]:
        x = int(det["x"] - det["width"] / 2)
        y = int(det["y"] - det["height"] / 2)
        w = int(det["width"])
        h = int(det["height"])
        return (x, y, w, h)

    def _is_center(self, x, y) -> bool:
        return 500 < x < 1000 and 400 < y < 600
    
    def find_closest_player(self, x: float, y: float) -> Player:
        seat_id = self._find_nearest_seat((x, y))
        return self.table.get_player(seat_id)
