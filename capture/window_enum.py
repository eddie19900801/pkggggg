import pygetwindow as gw

def list_visible_windows():
    windows = gw.getWindowsWithTitle("")
    window_list = []
    for w in windows:
        if w.title and w.visible:  # ✅ 修复此处属性
            window_list.append(w.title)
    return list(set(window_list))
