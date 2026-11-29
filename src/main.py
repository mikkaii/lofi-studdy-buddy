import tkinter as tk
import random
from timer import StudyTracker
from audio_player import AmbientAudio

class LoFiStudyBuddy:
    def __init__(self, root):
        self.root = root
        self.tracker = StudyTracker()
        self.audio = AmbientAudio()

        self.width = 260
        self.height = 230

        # Frameless, draggable, always-on-top desk card
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.configure(bg="#1e1e2e")

        # Spawn in bottom-right corner above taskbar
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.x = screen_w - self.width - 24
        self.y = screen_h - self.height - 64
        self.root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")

        self.frame = 0
        self.raindrops = [[random.randint(24, 118), random.randint(24, 96)] for _ in range(16)]

        # Pixel Scene Canvas
        self.canvas = tk.Canvas(
            root, width=self.width, height=145,
            bg="#1e1e2e", highlightthickness=2, highlightbackground="#45475a"
        )
        self.canvas.pack()

        # Drag window anywhere by grabbing the scene canvas
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<Button-3>", self.open_menu)

        # Control Bar
        controls = tk.Frame(root, bg="#181825", pady=6)
        controls.pack(fill="x")

        self.start_btn = tk.Button(
            controls, text="▶ Start", width=7, bg="#a6e3a1", fg="#11111b",
            font=("Consolas", 9, "bold"), relief="flat", command=self.toggle_timer
        )
        self.start_btn.pack(side="left", padx=(10, 4))

        reset_btn = tk.Button(
            controls, text="↺", width=3, bg="#45475a", fg="#cdd6f4",
            font=("Consolas", 9, "bold"), relief="flat", command=self.reset_timer
        )
        reset_btn.pack(side="left", padx=2)

        self.rain_btn = tk.Button(
            controls, text="🌧️", width=3, bg="#313244", fg="#cdd6f4",
            font=("Segoe UI Emoji", 9), relief="flat", command=self.toggle_rain
        )
        self.rain_btn.pack(side="right", padx=(2, 10))

        self.lofi_btn = tk.Button(
            controls, text="🎧", width=3, bg="#313244", fg="#cdd6f4",
            font=("Segoe UI Emoji", 9), relief="flat", command=self.toggle_lofi
        )
        self.lofi_btn.pack(side="right", padx=2)

        # Streak Footer
        self.streak_lbl = tk.Label(
            root, text="", bg="#1e1e2e", fg="#f9e2af", font=("Consolas", 8, "bold")
        )
        self.streak_lbl.pack(pady=(3, 0))

        self.update_streak_label()
        self.animate_loop()
        self.timer_tick()

    def start_drag(self, event):
        self.drag_x = event.x
        self.drag_y = event.y

    def on_drag(self, event):
        self.x = self.root.winfo_x() + (event.x - self.drag_x)
        self.y = self.root.winfo_y() + (event.y - self.drag_y)
        self.root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")

    def toggle_timer(self):
        self.tracker.running = not self.tracker.running
        self.start_btn.config(
            text="Pause" if self.tracker.running else "Start",
            bg="#f38ba8" if self.tracker.running else "#a6e3a1"
        )

    def reset_timer(self):
        self.tracker.reset()
        self.start_btn.config(text="Start", bg="#a6e3a1")

    def toggle_rain(self):
        active = self.audio.toggle_rain()
        self.rain_btn.config(bg="#89b4fa" if active else "#313244")

    def toggle_lofi(self):
        active = self.audio.toggle_lofi()
        self.lofi_btn.config(bg="#cba6f7" if active else "#313244")

    def update_streak_label(self):
        self.streak_lbl.config(
            text=f"🔥 {self.tracker.streak_days}-Day Streak  |  Today: {self.tracker.sessions_today} Pomodoros"
        )

    def draw_scene(self):
        c = self.canvas
        c.delete("all")

        # 1. Night Window Frame
        c.create_rectangle(20, 18, 122, 102, fill="#11111b", outline="#585b70", width=3)
        c.create_oval(92, 26, 108, 42, fill="#f9e2af", outline="")  # Moon

        # Animated Rain Streaks inside window
        for drop in self.raindrops:
            drop[0] -= 1
            drop[1] += 5
            if drop[1] > 98 or drop[0] < 24:
                drop[0] = random.randint(28, 118)
                drop[1] = 22
            c.create_line(drop[0], drop[1], drop[0] - 2, drop[1] + 6, fill="#89dceb", width=1)

        # Window crossbars
        c.create_line(71, 18, 71, 102, fill="#585b70", width=2)
        c.create_line(20, 60, 122, 60, fill="#585b70", width=2)

        # 2. Desk Surface
        c.create_rectangle(6, 104, self.width - 6, 140, fill="#313244", outline="")

        # 3. Pixel Study Character (subtle breathing/writing bob)
        bob = -2 if (self.frame % 6 < 3 and self.tracker.running) else 0
        # Hoodie body
        c.create_rectangle(148, 78 + bob, 192, 104, fill="#cba6f7", outline="#11111b", width=2)
        # Head
        c.create_rectangle(154, 48 + bob, 186, 78 + bob, fill="#f5e0dc", outline="#11111b", width=2)
        # Hair & Headphones
        c.create_rectangle(152, 44 + bob, 188, 56 + bob, fill="#45475a", outline="")
        c.create_rectangle(148, 56 + bob, 154, 70 + bob, fill="#f38ba8", outline="#11111b")
        c.create_rectangle(186, 56 + bob, 192, 70 + bob, fill="#f38ba8", outline="#11111b")

        # 4. Steaming Coffee Mug on Desk
        c.create_rectangle(210, 88, 228, 104, fill="#fab387", outline="#11111b", width=2)
        steam_shift = (self.frame % 4) * 2
        c.create_line(216, 84 - steam_shift, 214, 76 - steam_shift, fill="#cdd6f4", width=2)
        c.create_line(222, 82 - steam_shift, 224, 74 - steam_shift, fill="#cdd6f4", width=2)

        # 5. Glowing Timer HUD on Desk
        mode_color = "#a6e3a1" if self.tracker.mode == "FOCUS" else "#89b4fa"
        c.create_text(22, 122, anchor="w", text=self.tracker.formatted_time(), font=("Consolas", 15, "bold"), fill="#cdd6f4")
        c.create_text(105, 122, anchor="w", text=f"[{self.tracker.mode}]", font=("Consolas", 9, "bold"), fill=mode_color)

    def animate_loop(self):
        self.frame += 1
        self.draw_scene()
        self.root.after(140, self.animate_loop)

    def timer_tick(self):
        finished = self.tracker.tick()
        if finished:
            self.update_streak_label()
        self.root.after(1000, self.timer_tick)

    def open_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Switch Focus / Break", command=self.switch_mode)
        menu.add_separator()
        menu.add_command(label="Exit Study Buddy", command=self.quit_app)
        menu.tk_popup(event.x_root, event.y_root)

    def switch_mode(self):
        self.tracker.mode = "BREAK" if self.tracker.mode == "FOCUS" else "FOCUS"
        self.reset_timer()

    def quit_app(self):
        self.audio.stop_all()
        self.tracker.save()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = LoFiStudyBuddy(root)
    root.mainloop()