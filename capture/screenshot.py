import pygetwindow as gw
import pyautogui
from datetime import datetime
import os

def capture_window_by_title(title: str, save_dir="screenshots"):
    try:
        window = next(w for w in gw.getWindowsWithTitle(title) if w.title == title)
        if window is None or not window.visible:
            raise Exception(f"窗口不可见: {title}")

        # Bring window to front
        window.activate()
        bbox = (window.left, window.top, window.width, window.height)
        screenshot = pyautogui.screenshot(region=bbox)

        os.makedirs(save_dir, exist_ok=True)
        filename = f"{save_dir}/shot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        screenshot.save(filename)
        return filename
    except Exception as e:
        print(f"[ERROR] 截图失败: {e}")
        return None
