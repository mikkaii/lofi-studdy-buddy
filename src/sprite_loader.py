import os
import glob
from PIL import Image, ImageTk, ImageSequence

class SceneAnimator:
    def __init__(self, assets_dir="assets"):
        self.assets_dir = assets_dir
        self.raw_frames = []     # Original PIL.Image frames
        self.tk_frames = []      # Scaled ImageTk.PhotoImage cache
        self.cached_size = (0, 0)
        self.load_from_files()

    def load_from_files(self):
        """Checks for assets/scene.gif first, then numbered PNGs (assets/frame_*.png)."""
        gif_path = os.path.join(self.assets_dir, "scene.gif")
        if os.path.exists(gif_path):
            try:
                with Image.open(gif_path) as img:
                    self.raw_frames = [
                        frame.convert("RGBA") for frame in ImageSequence.Iterator(img)
                    ]
                return
            except Exception:
                self.raw_frames = []

        # Fallback: check for numbered PNG frames (frame_0.png, frame_1.png, ...)
        png_paths = sorted(glob.glob(os.path.join(self.assets_dir, "frame_*.png")))
        if png_paths:
            loaded = []
            for p in png_paths:
                try:
                    loaded.append(Image.open(p).convert("RGBA"))
                except Exception:
                    pass
            self.raw_frames = loaded

    def has_custom_art(self):
        return len(self.raw_frames) > 0

    def get_frame(self, frame_index, width, height):
        """Returns a scaled ImageTk.PhotoImage matching the current canvas size."""
        if not self.raw_frames:
            return None

        target_size = (max(1, int(width)), max(1, int(height)))
        if target_size != self.cached_size:
            self.tk_frames = [
                ImageTk.PhotoImage(
                    img.resize(target_size, Image.Resampling.NEAREST)
                )
                for img in self.raw_frames
            ]
            self.cached_size = target_size

        return self.tk_frames[frame_index % len(self.tk_frames)]