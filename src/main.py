import tkinter as tk
import random
from timer import StudyTracker
from audio_player import AmbientAudio

class LoFiStudyBuddy:
    def __init__(self, root):
        self.root = root
        self.tracker = StudyTracker()
        self.audio = AmbientAudio()

        # Base dimensions (includes 28px task bar)
        self.base_w = 260
        self.base_h = 258
        self.width = 260
        self.height = 258
        self.task_h = 28
        self.controls_h = 38
        self.footer_h = 24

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
        self.interaction_mode = None
        self.hover_exit = False
        self.raindrops = [[random.uniform(0.05, 0.95), random.uniform(0.05, 0.95)] for _ in range(18)]

        # 1. Pixel Scene Canvas
        self.canvas = tk.Canvas(
            root, width=self.width, height=self.get_canvas_h(),
            bg="#1e1e2e", highlightthickness=2, highlightbackground="#45475a"
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Button-3>", self.open_menu)

        # 2. Interactive Current Task Banner
        self.task_frame = tk.Frame(root, bg="#252538", height=self.task_h)
        self.task_frame.pack(fill="x")
        self.task_frame.pack_propagate(False)

        self.check_btn = tk.Button(
            self.task_frame, text="☐", bg="#252538", fg="#a6e3a1",
            activebackground="#252538", activeforeground="#a6e3a1",
            font=("Segoe UI Symbol", 11, "bold"), relief="flat", bd=0,
            cursor="hand2", command=self.toggle_task
        )
        self.check_btn.pack(side="left", padx=(8, 2))

        self.task_lbl = tk.Label(
            self.task_frame, text="", bg="#252538", fg="#cdd6f4",
            font=("Consolas", 8, "bold"), anchor="w", cursor="xterm"
        )
        self.task_lbl.pack(side="left", fill="x", expand=True, padx=(2, 8))
        self.task_lbl.bind("<Button-1>", self.start_edit_task)

        self.task_entry = tk.Entry(
            self.task_frame, bg="#313244", fg="#cdd6f4", insertbackground="#cdd6f4",
            font=("Consolas", 8, "bold"), relief="flat"
        )
        self.task_entry.bind("<Return>", self.finish_edit_task)
        self.task_entry.bind("<Escape>", self.cancel_edit_task)
        self.task_entry.bind("<FocusOut>", self.finish_edit_task)

        # 3. Control Bar
        controls = tk.Frame(root, bg="#181825", height=self.controls_h, pady=6)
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

        # 4. Footer Bar (Streak text + Resize Grip)
        footer = tk.Frame(root, bg="#1e1e2e", height=self.footer_h)
        footer.pack(fill="x", side="bottom")

        self.streak_lbl = tk.Label(
            footer, text="", bg="#1e1e2e", fg="#f9e2af", font=("Consolas", 8, "bold")
        )
        self.streak_lbl.pack(side="left", padx=(10, 0), pady=2)

        self.resize_grip = tk.Label(
            footer, text="◢", bg="#1e1e2e", fg="#6c7086",
            font=("Segoe UI", 9), cursor="size_nw_se"
        )
        self.resize_grip.pack(side="right", padx=(0, 4))
        self.resize_grip.bind("<Button-1>", self.start_resize)
        self.resize_grip.bind("<B1-Motion>", self.do_resize)
        self.resize_grip.bind("<ButtonRelease-1>", self.on_mouse_up)

        self.refresh_task_ui()
        self.update_streak_label()
        self.animate_loop()
        self.timer_tick()

    # --- Task Banner Methods ---
    def refresh_task_ui(self):
        if self.tracker.task_done:
            self.check_btn.config(text="☑", fg="#a6e3a1")
            self.task_lbl.config(
                text=self.tracker.current_task,
                fg="#7f849c",
                font=("Consolas", 8, "overstrike")
            )
        else:
            self.check_btn.config(text="☐", fg="#89b4fa")
            self.task_lbl.config(
                text=self.tracker.current_task,
                fg="#cdd6f4",
                font=("Consolas", 8, "bold")
            )

    def toggle_task(self):
        self.tracker.toggle_task_done()
        self.refresh_task_ui()

    def start_edit_task(self, event=None):
        self.task_lbl.pack_forget()
        self.task_entry.delete(0, tk.END)
        if self.tracker.current_task != "Click to set focus goal...":
            self.task_entry.insert(0, self.tracker.current_task)
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(2, 8), pady=3)
        self.task_entry.focus_force()

    def finish_edit_task(self, event=None):
        if self.task_entry.winfo_ismapped():
            new_text = self.task_entry.get()
            if new_text.strip():
                self.tracker.set_task(new_text)
            self.task_entry.pack_forget()
            self.task_lbl.pack(side="left", fill="x", expand=True, padx=(2, 8))
            self.refresh_task_ui()

    def cancel_edit_task(self, event=None):
        self.task_entry.pack_forget()
        self.task_lbl.pack(side="left", fill="x", expand=True, padx=(2, 8))
        self.refresh_task_ui()

    # --- Window Drag, Resize, & Exit ---
    def get_canvas_h(self):
        return max(120, self.height - self.task_h - self.controls_h - self.footer_h)

    def is_over_exit(self, x, y):
        return (self.width - 28) <= x <= (self.width - 6) and 6 <= y <= 26

    def on_mouse_move(self, event):
        over = self.is_over_exit(event.x, event.y)
        if over != self.hover_exit:
            self.hover_exit = over
            self.canvas.config(cursor="hand2" if over else "arrow")

    def on_mouse_down(self, event):
        if self.is_over_exit(event.x, event.y):
            self.quit_app()
            return
        self.interaction_mode = "DRAG"
        self.drag_x = event.x
        self.drag_y = event.y

    def on_mouse_drag(self, event):
        if self.interaction_mode == "DRAG":
            self.x = self.root.winfo_x() + (event.x - self.drag_x)
            self.y = self.root.winfo_y() + (event.y - self.drag_y)
            self.root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")

    def start_resize(self, event):
        self.interaction_mode = "RESIZE"
        self.resize_start_x = event.x_root
        self.resize_start_y = event.y_root
        self.start_w = self.width
        self.start_h = self.height

    def do_resize(self, event):
        if self.interaction_mode == "RESIZE":
            dx = event.x_root - self.resize_start_x
            dy = event.y_root - self.resize_start_y
            self.width = max(220, min(560, self.start_w + dx))
            self.height = max(220, min(530, self.start_h + dy))
            self.canvas.config(width=self.width, height=self.get_canvas_h())
            self.root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")

    def on_mouse_up(self, event):
        self.interaction_mode = None

    # --- Timer & Audio ---
    def toggle_timer(self):
        self.tracker.running = not self.tracker.running
        self.start_btn.config(
            text="⏸ Pause" if self.tracker.running else "▶ Start",
            bg="#f38ba8" if self.tracker.running else "#a6e3a1"
        )

    def reset_timer(self):
        self.tracker.reset()
        self.start_btn.config(text="▶ Start", bg="#a6e3a1")

    def toggle_rain(self):
        active = self.audio.toggle_rain()
        self.rain_btn.config(bg="#89b4fa" if active else "#313244")

    def toggle_lofi(self):
        active = self.audio.toggle_lofi()
        self.lofi_btn.config(bg="#cba6f7" if active else "#313244")

    def update_streak_label(self):
        self.streak_lbl.config(
            text=f"🔥 {self.tracker.streak_days}d Streak | Today: {self.tracker.sessions_today}"
        )

    # --- Pixel Scene Rendering ---
    def draw_scene(self):
        c = self.canvas
        c.delete("all")

        ch = self.get_canvas_h()
        sx = self.width / self.base_w
        sy = ch / 145.0

        # 1. Night Window Frame
        wx1, wy1, wx2, wy2 = 20 * sx, 18 * sy, 122 * sx, 102 * sy
        c.create_rectangle(wx1, wy1, wx2, wy2, fill="#11111b", outline="#585b70", width=3)
        c.create_oval(92 * sx, 26 * sy, 108 * sx, 42 * sy, fill="#f9e2af", outline="")

        win_w = wx2 - wx1
        win_h = wy2 - wy1
        for drop in self.raindrops:
            drop[0] -= 0.012
            drop[1] += 0.055
            if drop[1] > 0.94 or drop[0] < 0.04:
                drop[0] = random.uniform(0.1, 0.95)
                drop[1] = 0.04
            rx = wx1 + drop[0] * win_w
            ry = wy1 + drop[1] * win_h
            c.create_line(rx, ry, rx - 2 * sx, ry + 6 * sy, fill="#89dceb", width=1)

        c.create_line((wx1 + wx2) / 2, wy1, (wx1 + wx2) / 2, wy2, fill="#585b70", width=2)
        c.create_line(wx1, (wy1 + wy2) / 2, wx2, (wy1 + wy2) / 2, fill="#585b70", width=2)

        # 2. Desk Surface
        desk_top = 104 * sy
        c.create_rectangle(6, desk_top, self.width - 6, ch - 4, fill="#313244", outline="")

        # 3. Pixel Study Character
        bob = (-2 * sy) if (self.frame % 6 < 3 and self.tracker.running) else 0
        c.create_rectangle(148 * sx, 78 * sy + bob, 192 * sx, desk_top, fill="#cba6f7", outline="#11111b", width=2)
        c.create_rectangle(154 * sx, 48 * sy + bob, 186 * sx, 78 * sy + bob, fill="#f5e0dc", outline="#11111b", width=2)
        c.create_rectangle(152 * sx, 44 * sy + bob, 188 * sx, 56 * sy + bob, fill="#45475a", outline="")
        c.create_rectangle(148 * sx, 56 * sy + bob, 154 * sx, 70 * sy + bob, fill="#f38ba8", outline="#11111b")
        c.create_rectangle(186 * sx, 56 * sy + bob, 192 * sx, 70 * sy + bob, fill="#f38ba8", outline="#11111b")

        # 4. Steaming Coffee Mug
        c.create_rectangle(210 * sx, 88 * sy, 228 * sx, desk_top, fill="#fab387", outline="#11111b", width=2)
        steam_shift = (self.frame % 4) * 2 * sy
        c.create_line(216 * sx, 84 * sy - steam_shift, 214 * sx, 76 * sy - steam_shift, fill="#cdd6f4", width=2)
        c.create_line(222 * sx, 82 * sy - steam_shift, 224 * sx, 74 * sy - steam_shift, fill="#cdd6f4", width=2)

        # 5. Glowing Timer HUD
        mode_color = "#a6e3a1" if self.tracker.mode == "FOCUS" else "#89b4fa"
        timer_font_size = max(13, int(15 * min(sx, sy)))
        mode_font_size = max(8, int(9 * min(sx, sy)))
        hud_y = (desk_top + ch - 4) / 2
        c.create_text(20 * sx, hud_y, anchor="w", text=self.tracker.formatted_time(), font=("Consolas", timer_font_size, "bold"), fill="#cdd6f4")
        c.create_text(105 * sx, hud_y, anchor="w", text=f"[{self.tracker.mode}]", font=("Consolas", mode_font_size, "bold"), fill=mode_color)

        # 6. Top-Right Exit Button (✕)
        btn_bg = "#f38ba8" if self.hover_exit else "#313244"
        btn_fg = "#11111b" if self.hover_exit else "#cdd6f4"
        c.create_rectangle(self.width - 28, 6, self.width - 6, 26, fill=btn_bg, outline="#585b70", width=1)
        c.create_text(self.width - 17, 16, text="✕", font=("Segoe UI", 9, "bold"), fill=btn_fg)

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