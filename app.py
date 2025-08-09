# import tkinter as tk
# from ui.control_panel import ControlPanel

# if __name__ == "__main__":
#     root = tk.Tk()
#     root.title("Poker Vision Capture Panel")
#     root.geometry("1000x200")

#     panel = ControlPanel(root)
#     panel.pack(padx=10, pady=10, fill="x")

#     root.mainloop()

import tkinter as tk
import json
from pathlib import Path
from PIL import Image
from core.recognition_parser import RecognitionParser
from ui.ui_canvas import PokerVisionUI

def load_table_state():
    with open("detect_objects.json", "r") as f:
        detect_data = json.load(f)
    with open("detect_cards.json", "r") as f:
        card_data = json.load(f)

    # 加载截图
    image = Image.open("table.png")  # ← 使用根目录的 table.png

    # 初始化识别解析器
    parser = RecognitionParser(detect_data, card_data, image)
    table = parser.parse()
    return table

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1000x700")
    root.title("Poker Vision AI")

    table = load_table_state()

    ui = PokerVisionUI(root)
    ui.pack(fill="both", expand=True)
    ui.sync_table_state(table)  # 显示到界面（或打印）

    root.mainloop()
