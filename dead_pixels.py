import random
import tkinter as tk
from tkinter import ttk

APP_TITLE = "Dead Pixels"
PIXEL_MM = 0.5
WARNINGS = (
    "Это визуальная симуляция, а не настоящие повреждённые пиксели.",
    "Пятно отображается только внутри окна приложения.",
    "Файлы и настройки Windows не изменяются.",
    "Нажмите по заражённой области 3 раза, чтобы очистить её.",
    "Нажмите Esc или кнопку «Остановить» в любой момент."
)


class DeadPixelsApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("440x440")
        self.root.minsize(400, 400)
        self.root.configure(bg="#101318")
        self.speed = tk.IntVar(value=180)
        self.running = False
        self.infected = set()
        self.click_count = 0
        self.pixel_px = 1
        self.after_id = None
        self._build_setup()
        self.root.bind("<Escape>", lambda _e: self.stop())

    def _build_setup(self):
        panel = tk.Frame(self.root, bg="#101318", padx=26, pady=22)
        panel.pack(fill="both", expand=True)
        tk.Label(panel, text="DEAD PIXELS", fg="#f3f4f6", bg="#101318",
                 font=("Segoe UI", 25, "bold")).pack(anchor="w")
        tk.Label(panel, text="Симулятор распространения мёртвых пикселей",
                 fg="#9ca3af", bg="#101318", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 18))
        warning_box = tk.Frame(panel, bg="#202630", padx=14, pady=12)
        warning_box.pack(fill="x")
        tk.Label(warning_box, text="ПРЕДУПРЕЖДЕНИЯ", fg="#fbbf24", bg="#202630",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        for warning in WARNINGS:
            tk.Label(warning_box, text="• " + warning, justify="left", wraplength=360,
                     anchor="w", fg="#e5e7eb", bg="#202630",
                     font=("Segoe UI", 9)).pack(fill="x", pady=2)
        tk.Label(panel, text="Скорость распространения (пикселей/сек.)",
                 fg="#e5e7eb", bg="#101318", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(22, 7))
        speed_row = tk.Frame(panel, bg="#101318")
        speed_row.pack(fill="x")
        ttk.Scale(speed_row, from_=10, to=1200, variable=self.speed,
                  orient="horizontal").pack(side="left", fill="x", expand=True, padx=(0, 12))
        self.speed_value = tk.Label(speed_row, text="180", fg="#f3f4f6",
                                    bg="#101318", font=("Segoe UI", 11, "bold"), width=6)
        self.speed_value.pack(side="right")
        self.speed.trace_add("write", self._update_speed_label)
        tk.Label(panel, text="Размер пикселя: 0,5 мм (приблизительно, по DPI)",
                 fg="#9ca3af", bg="#101318", font=("Segoe UI", 9)).pack(anchor="w", pady=(12, 18))
        buttons = tk.Frame(panel, bg="#101318")
        buttons.pack(side="bottom", fill="x")
        tk.Button(buttons, text="СВЕРНУТЬ", command=self.root.iconify,
                  bg="#374151", fg="white", activebackground="#4b5563",
                  activeforeground="white", relief="flat", cursor="hand2",
                  font=("Segoe UI", 10, "bold"), pady=12).pack(side="left", fill="x", expand=True, padx=(0, 6))
        tk.Button(buttons, text="ЗАПУСТИТЬ", command=self.start, bg="#dc2626", fg="white",
                  activebackground="#b91c1c", activeforeground="white", relief="flat",
                  cursor="hand2", font=("Segoe UI", 12, "bold"), pady=12).pack(side="left", fill="x", expand=True, padx=(6, 0))

    def _update_speed_label(self, *_):
        self.speed_value.config(text=str(int(self.speed.get())))

    def start(self):
        self.running = True
        self.infected.clear()
        self.click_count = 0
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#010101")
        # Windows color-key transparency: only the black infection marks cover the desktop.
        self.root.attributes("-transparentcolor", "#010101")
        self.canvas = tk.Canvas(self.root, bg="#010101", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-1>", self._on_click)
        self.root.bind("<Escape>", lambda _e: self.stop())
        self.root.bind("<Control-Shift-Q>", lambda _e: self.stop())
        self.root.update_idletasks()
        dpi = self.root.winfo_fpixels("1i")
        self.pixel_px = max(1, round(dpi * PIXEL_MM / 25.4))
        self.cols = max(1, self.root.winfo_screenwidth() // self.pixel_px)
        self.rows = max(1, self.root.winfo_screenheight() // self.pixel_px)
        self.status = self.canvas.create_text(18, 18, anchor="nw", fill="#d1d5db",
            text="ЗАРАЖЕНИЕ: 0 | Нажмите на чёрную область 3 раза | Esc — выход",
            font=("Segoe UI", 10, "bold"))
        self.minimize_button = tk.Button(self.root, text="СВЕРНУТЬ", command=self.minimize,
            bg="#374151", fg="white", activebackground="#4b5563",
            activeforeground="white", relief="flat", padx=12, pady=6)
        self.minimize_button.place(relx=1.0, x=-166, y=12, anchor="ne")
        self.stop_button = tk.Button(self.root, text="ОСТАНОВИТЬ (Esc)", command=self.stop,
            bg="#374151", fg="white", activebackground="#4b5563",
            activeforeground="white", relief="flat", padx=12, pady=6)
        self.stop_button.place(relx=1.0, x=-14, y=12, anchor="ne")
        self._infect((random.randrange(self.cols), random.randrange(self.rows)))
        self._schedule_tick()

    def minimize(self):
        # Hide the full-screen simulation in the taskbar; the simulation keeps running.
        self.root.iconify()

    def _infect(self, cell):
        if cell in self.infected:
            return
        x, y = cell
        if not (0 <= x < self.cols and 0 <= y < self.rows):
            return
        self.infected.add(cell)
        px, py = x * self.pixel_px, y * self.pixel_px
        self.canvas.create_rectangle(px, py, px + self.pixel_px, py + self.pixel_px,
                                     fill="black", outline="black", tags=("infected",))

    def _schedule_tick(self):
        if not self.running:
            return
        amount = max(1, int(self.speed.get() / 20))
        for _ in range(amount):
            x, y = random.choice(tuple(self.infected))
            dx, dy = random.choice(((1, 0), (-1, 0), (0, 1), (0, -1),
                                    (1, 1), (-1, -1), (1, -1), (-1, 1)))
            self._infect((x + dx, y + dy))
        self.canvas.itemconfigure(self.status,
            text=f"ЗАРАЖЕНО: {len(self.infected):,} | Скорость: {int(self.speed.get())}/сек. | Три нажатия по пятну")
        self.after_id = self.root.after(50, self._schedule_tick)

    def _on_click(self, event):
        if not self.running:
            return
        cell = (event.x // self.pixel_px, event.y // self.pixel_px)
        if cell in self.infected:
            self.click_count += 1
            if self.click_count >= 3:
                self.stop(cleaned=True)

    def stop(self, cleaned=False):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.running = False
        self.root.destroy()


def main():
    root = tk.Tk()
    DeadPixelsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
