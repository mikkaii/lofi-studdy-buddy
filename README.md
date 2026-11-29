# Lo-Fi Study Buddy

A lightweight, always-on-top desktop study timer built with Python and Tkinter. It sits in the corner of your screen while you work, combining a Pomodoro timer, a task list, ambient audio toggles, and support for custom animated desk scenes.

## Features

- **Draggable and Resizable Window:** Frameless, always-on-top widget that can be dragged anywhere on screen, resized from the bottom-right corner, and closed with the top-right exit button.
- **Custom Sprite Support:** Includes a built-in rainy night pixel scene by default, or automatically loads your own `assets/scene.gif` or numbered `assets/frame_*.png` files using Pillow.
- **Pomodoro Timer and Streak Tracking:** Supports switching between Focus and Break modes, custom timer durations, and automatic saving of daily sessions and study streaks to `study_data.json`.
- **Task List:** Scrollable checklist where you can add tasks, check them off, delete individual items, or clear all completed tasks at once.
- **Ambient Audio:** Toggle looping rain and lo-fi tracks independently from the `audio/` folder using `pygame.mixer`.
- **Windows Launcher:** Includes `Launch_Buddy.bat` to run the widget silently via `pythonw` without keeping a terminal window open.

## Project Structure

```text
lofi-studdy-buddy/
├── assets/               # Optional custom scene.gif or frame_*.png files
├── audio/                # Optional looping rain.wav and lofi.wav files
├── src/
│   ├── main.py           # Window layout, scaling canvas, and event loop
│   ├── timer.py          # Timer logic, task management, and JSON saving
│   ├── sprite_loader.py  # GIF/PNG loader and nearest-neighbor scaling
│   └── audio_player.py   # Ambient audio playback controller
├── Launch_Buddy.bat      # Silent Windows launcher
├── requirements.txt      # Dependencies (pygame, pillow)
└── README.md
