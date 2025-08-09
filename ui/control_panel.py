import tkinter as tk
from tkinter import ttk
from capture.window_enum import list_visible_windows
from capture.screenshot import capture_window_by_title

class ControlPanel(tk.Frame):
    def __init__(self, parent, on_window_change=None):
        super().__init__(parent)
        self.parent = parent
        self.on_window_change = on_window_change

        self.window_title = tk.StringVar()
        self.screenshot_freq = tk.StringVar(value="3")

        self.build_ui()
        self.refresh_windows()

    def build_ui(self):
        tk.Label(self, text="选择窗口:").grid(row=0, column=0, padx=5)
        self.window_combo = ttk.Combobox(self, textvariable=self.window_title, state="readonly")
        self.window_combo.grid(row=0, column=1, padx=5)

        tk.Label(self, text="截图频率(秒):").grid(row=0, column=2, padx=5)
        self.freq_entry = tk.Entry(self, textvariable=self.screenshot_freq, width=5)
        self.freq_entry.grid(row=0, column=3, padx=5)

        tk.Button(self, text="开始截图", command=self.start_loop).grid(row=0, column=4, padx=5)
        tk.Button(self, text="停止", command=self.stop_loop).grid(row=0, column=5, padx=5)
        tk.Button(self, text="立即截图", command=self.manual_capture).grid(row=0, column=6, padx=5)
        tk.Button(self, text="刷新窗口", command=self.refresh_windows).grid(row=0, column=7, padx=5)

    def refresh_windows(self):
        windows = list_visible_windows()
        self.window_combo['values'] = windows
        if windows:
            self.window_combo.current(0)
            self.window_title.set(windows[0])

    def manual_capture(self):
        title = self.window_title.get()
        path = capture_window_by_title(title)
        if path:
            print(f"[截图成功] {path}")

    def start_loop(self):
        self.stop_loop()
        self.loop_running = True
        self.schedule_capture()

    def stop_loop(self):
        self.loop_running = False

    def schedule_capture(self):
        if self.loop_running:
            self.manual_capture()
            delay_ms = int(float(self.screenshot_freq.get()) * 1000)
            self.after(delay_ms, self.schedule_capture)
    