from tkinter import Toplevel, Button, DISABLED
from ui.card import RANKS, SUITS, SUIT_SYMBOL, normalize_card

class CardPickerDialog(Toplevel):
    """
    52 张牌选择器：13 行（A..2），每行 4 列（H/D/S/C）。
    支持 exclude=set([...]) 禁用已出现的牌；红色花色（♥♦）显示为红色。
    """
    def __init__(self, master, on_pick, title="选择牌", exclude=None):
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.on_pick = on_pick
        self.exclude = set(normalize_card(c) for c in (exclude or []))

        for r, rank in enumerate(RANKS):
            for c, suit in enumerate(SUITS):
                code = normalize_card(f"{rank}{suit}")
                text = f"{rank}{SUIT_SYMBOL[suit]}"
                fg = "red" if suit in ("H", "D") else "black"
                state = DISABLED if code in self.exclude else "normal"
                btn = Button(self, text=text, width=6, fg=fg, state=state,
                             command=lambda v=code: self._pick(v))
                btn.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")

        for r in range(len(RANKS)):
            self.grid_rowconfigure(r, weight=1)
        for c in range(len(SUITS)):
            self.grid_columnconfigure(c, weight=1)

        self.transient(master)
        self.grab_set()
        self.focus_set()
        self._center_to_parent()

    def _center_to_parent(self):
        self.update_idletasks()
        try:
            p = self.winfo_toplevel()
            x = p.winfo_rootx() + (p.winfo_width() - self.winfo_width()) // 2
            y = p.winfo_rooty() + (p.winfo_height() - self.winfo_height()) // 2
            self.geometry(f"+{max(0,x)}+{max(0,y)}")
        except Exception:
            pass

    def _pick(self, card_code: str):
        try:
            if self.on_pick:
                self.on_pick(card_code)  # 返回标准编码，如 '10H'
        finally:
            self.destroy()
