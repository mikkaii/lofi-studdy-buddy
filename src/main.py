import tkinter as tk
import random
from timer import StudyTracker
from audio_player import AmbientAudio
from sprite_loader import SceneAnimator

class LoFiStudyBuddy:
    def __init__(self, root):
        self.root = root
        self.tracker = StudyTracker()
        self.audio = AmbientAudio()
        self.animator = SceneAnimator("assets")
        
        # Base dimensions (taller to fit multi-task list cleanly)
        self.base_w = 275
        self.base_h = 345
        self.width = 275
        self.height = 345
        self.task_panel_h = 112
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

        # 2. Multi-Task Planner Section
        self.task_section = tk.Frame(root, bg="#252538", height=self.task_panel_h)
        self.task_section.pack(fill="x")
        self.task_section.pack_propagate(False)

        # Input row for adding tasks + Clear Done button
        input_row = tk.Frame(self.task_section, bg="#252538")
        input_row.pack(fill="x", padx=8, pady=(6, 4))

        self.new_task_entry = tk.Entry(
            input_row, bg="#313244", fg="#cdd6f4", insertbackground="#cdd6f4",
            font=("Consolas", 8), relief="flat"
        )
        self.new_task_entry.pack(side="left", fill="x", expand=True, ipady=2)
        self.new_task_entry.insert(0, "New task...")
        self.new_task_entry.config(fg="#7f849c")
        self.new_task_entry.bind("<FocusIn>", self.clear_placeholder)
        self.new_task_entry.bind("<FocusOut>", self.restore_placeholder)
        self.new_task_entry.bind("<Return>", self.handle_add_task)

        add_btn = tk.Button(
            input_row, text="+", width=2, bg="#89b4fa", fg="#11111b",
            font=("Consolas", 8, "bold"), relief="flat", cursor="hand2",
            command=self.handle_add_task
        )
        add_btn.pack(side="left", padx=(4, 0))

        self.clear_done_btn = tk.Button(
            input_row, text="Clear Done", bg="#313244", fg="#f38ba8",
            font=("Consolas", 7, "bold"), relief="flat", cursor="hand2",
            command=self.handle_clear_done
        )
        self.clear_done_btn.pack(side="right", padx=(4, 0))

        # Scrollable container for tasks
        list_wrapper = tk.Frame(self.task_section, bg="#252538")
        list_wrapper.pack(fill="both", expand=True, padx=6, pady=(0, 4))

        self.task_canvas = tk.Canvas(list_wrapper, bg="#252538", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(list_wrapper, orient="vertical", command=self.task_canvas.yview)
        self.task_list_frame = tk.Frame(self.task_canvas, bg="#252538")

        self.task_list_frame.bind(
            "<Configure>",
            lambda e: self.task_canvas.configure(scrollregion=self.task_canvas.bbox("all"))
        )
        self.task_canvas.create_window((0, 0), window=self.task_list_frame, anchor="nw")
        self.task_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.task_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Enable mousewheel scrolling when hovering over the task list
        self.task_canvas.bind("<Enter>", lambda e: self.task_canvas.bind_all("<MouseWheel>", self.on_task_scroll))
        self.task_canvas.bind("<Leave>", lambda e: self.task_canvas.unbind_all("<MouseWheel>"))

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

        settings_btn = tk.Button(
            controls, text="⚙", width=3, bg="#313244", fg="#cdd6f4",
            font=("Segoe UI Symbol", 9), relief="flat", command=self.open_settings_dialog
        )
        settings_btn.pack(side="right", padx=(2, 10))

        self.rain_btn = tk.Button(
            controls, text="🌧️", width=3, bg="#313244", fg="#cdd6f4",
            font=("Segoe UI Emoji", 9), relief="flat", command=self.toggle_rain
        )
        self.rain_btn.pack(side="right", padx=2)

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

        self.refresh_task_list()
        self.update_streak_label()
        self.animate_loop()
        self.timer_tick()

    # --- Task List Helpers ---
    def clear_placeholder(self, event):
        if self.new_task_entry.get() == "New task...":
            self.new_task_entry.delete(0, tk.END)
            self.new_task_entry.config(fg="#cdd6f4")

    def restore_placeholder(self, event):
        if not self.new_task_entry.get().strip():
            self.new_task_entry.delete(0, tk.END)
            self.new_task_entry.insert(0, "New task...")
            self.new_task_entry.config(fg="#7f849c")

    def on_task_scroll(self, event):
        self.task_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def handle_add_task(self, event=None):
        text = self.new_task_entry.get()
        if text.strip() and text != "New task...":
            self.tracker.add_task(text)
            self.new_task_entry.delete(0, tk.END)
            self.refresh_task_list()

    def handle_toggle_task(self, index):
        self.tracker.toggle_task(index)
        self.refresh_task_list()

    def handle_remove_task(self, index):
        self.tracker.remove_task(index)
        self.refresh_task_list()

    def handle_clear_done(self):
        self.tracker.clear_completed_tasks()
        self.refresh_task_list()

    def refresh_task_list(self):
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()

        has_done = any(t["done"] for t in self.tracker.tasks)
        self.clear_done_btn.config(state="normal" if has_done else "disabled")

        if not self.tracker.tasks:
            empty_lbl = tk.Label(
                self.task_list_frame, text="No tasks yet — add one above!",
                bg="#252538", fg="#7f849c", font=("Consolas", 8, "italic")
            )
            empty_lbl.pack(anchor="w", padx=4, pady=6)
            return

        for idx, task in enumerate(self.tracker.tasks):
            row = tk.Frame(self.task_list_frame, bg="#252538")
            row.pack(fill="x", pady=1)

            chk_txt = "☑" if task["done"] else "☐"
            chk_fg = "#a6e3a1" if task["done"] else "#89b4fa"
            chk = tk.Button(
                row, text=chk_txt, bg="#252538", fg=chk_fg,
                activebackground="#252538", activeforeground=chk_fg,
                font=("Segoe UI Symbol", 9, "bold"), relief="flat", bd=0,
                cursor="hand2", command=lambda i=idx: self.handle_toggle_task(i)
            )
            chk.pack(side="left", padx=(2, 2))

            lbl_fg = "#7f849c" if task["done"] else "#cdd6f4"
            lbl_font = ("Consolas", 8, "overstrike") if task["done"] else ("Consolas", 8)
            lbl = tk.Label(
                row, text=task["text"], bg="#252538", fg=lbl_fg,
                font=lbl_font, anchor="w", width=26
            )
            lbl.pack(side="left", fill="x", expand=True)

            del_btn = tk.Button(
                row, text="×", bg="#252538", fg="#f38ba8",
                activebackground="#252538", activeforeground="#f38ba8",
                font=("Consolas", 9, "bold"), relief="flat", bd=0,
                cursor="hand2", command=lambda i=idx: self.handle_remove_task(i)
            )
            del_btn.pack(side="right", padx=(2, 4))

    # --- Custom Timer Duration Dialog ---
    def open_settings_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Timer Settings")
        dlg.configure(bg="#1e1e2e")
        dlg.resizable(False, False)
        dlg.attributes("-topmost", True)
        dlg.geometry(f"230x145+{self.x + 20}+{self.y + 40}")

        tk.Label(dlg, text="Focus Duration (mins):", bg="#1e1e2e", fg="#cdd6f4", font=("Consolas", 9)).pack(pady=(12, 2))
        focus_entry = tk.Entry(dlg, width=10, justify="center", bg="#313244", fg="#a6e3a1", font=("Consolas", 10, "bold"), relief="flat")
        focus_entry.insert(0, str(self.tracker.focus_minutes))
        focus_entry.pack()

        tk.Label(dlg, text="Break Duration (mins):", bg="#1e1e2e", fg="#cdd6f4", font=("Consolas", 9)).pack(pady=(8, 2))
        break_entry = tk.Entry(dlg, width=10, justify="center", bg="#313244", fg="#89b4fa", font=("Consolas", 10, "bold"), relief="flat")
        break_entry.insert(0, str(self.tracker.break_minutes))
        break_entry.pack()

        def save_settings():
            try:
                f_val = int(focus_entry.get())
                b_val = int(break_entry.get())
                self.tracker.set_durations(f_val, b_val)
                self.start_btn.config(text="▶ Start", bg="#a6e3a1")
                dlg.destroy()
            except ValueError:
                pass  # Ignore non-numeric input

        tk.Button(
            dlg, text="Save", width=10, bg="#cba6f7", fg="#11111b",
            font=("Consolas", 9, "bold"), relief="flat", command=save_settings
        ).pack(pady=12)

    # --- Window Drag, Resize, & Exit ---
    def get_canvas_h(self):
        return max(120, self.height - self.task_panel_h - self.controls_h - self.footer_h)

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
            self.width = max(240, min(560, self.start_w + dx))
            self.height = max(310, min(620, self.start_h + dy))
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
        desk_top = 104 * sy

        if self.animator.has_custom_art():
            # Render your custom animated GIF / PNG frames
            tk_img = self.animator.get_frame(self.frame, self.width - 4, ch - 4)
            c.create_image(2, 2, anchor="nw", image=tk_img)
            # Subtle semi-dark bar at the bottom so the timer text stays easy to read
            c.create_rectangle(6, desk_top, self.width - 6, ch - 4, fill="#11111b", stipple="gray50", outline="")
        else:
            # Built-in procedural pixel scene fallback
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

            c.create_rectangle(6, desk_top, self.width - 6, ch - 4, fill="#313244", outline="")

            bob = (-2 * sy) if (self.frame % 6 < 3 and self.tracker.running) else 0
            c.create_rectangle(148 * sx, 78 * sy + bob, 192 * sx, desk_top, fill="#cba6f7", outline="#11111b", width=2)
            c.create_rectangle(154 * sx, 48 * sy + bob, 186 * sx, 78 * sy + bob, fill="#f5e0dc", outline="#11111b", width=2)
            c.create_rectangle(152 * sx, 44 * sy + bob, 188 * sx, 56 * sy + bob, fill="#45475a", outline="")
            c.create_rectangle(148 * sx, 56 * sy + bob, 154 * sx, 70 * sy + bob, fill="#f38ba8", outline="#11111b")
            c.create_rectangle(186 * sx, 56 * sy + bob, 192 * sx, 70 * sy + bob, fill="#f38ba8", outline="#11111b")

            c.create_rectangle(210 * sx, 88 * sy, 228 * sx, desk_top, fill="#fab387", outline="#11111b", width=2)
            steam_shift = (self.frame % 4) * 2 * sy
            c.create_line(216 * sx, 84 * sy - steam_shift, 214 * sx, 76 * sy - steam_shift, fill="#cdd6f4", width=2)
            c.create_line(222 * sx, 82 * sy - steam_shift, 224 * sx, 74 * sy - steam_shift, fill="#cdd6f4", width=2)

        # Glowing Timer HUD (always visible on top)
        mode_color = "#a6e3a1" if self.tracker.mode == "FOCUS" else "#89b4fa"
        timer_font_size = max(13, int(15 * min(sx, sy)))
        mode_font_size = max(8, int(9 * min(sx, sy)))
        hud_y = (desk_top + ch - 4) / 2
        c.create_text(20 * sx, hud_y, anchor="w", text=self.tracker.formatted_time(), font=("Consolas", timer_font_size, "bold"), fill="#cdd6f4")
        c.create_text(105 * sx, hud_y, anchor="w", text=f"[{self.tracker.mode}]", font=("Consolas", mode_font_size, "bold"), fill=mode_color)

        # Top-Right Exit Button (✕)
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
        menu.add_command(label="Timer Settings...", command=self.open_settings_dialog)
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