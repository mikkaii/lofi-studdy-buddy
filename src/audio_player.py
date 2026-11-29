import os
import pygame

class AmbientAudio:
    def __init__(self):
        self.available = False
        self.rain_on = False
        self.lofi_on = False
        self.rain_sound = None
        self.lofi_sound = None

        try:
            pygame.mixer.init()
            self.available = True
            if os.path.exists("audio/rain.wav"):
                self.rain_sound = pygame.mixer.Sound("audio/rain.wav")
                self.rain_sound.set_volume(0.35)
            if os.path.exists("audio/lofi.wav"):
                self.lofi_sound = pygame.mixer.Sound("audio/lofi.wav")
                self.lofi_sound.set_volume(0.45)
        except Exception:
            self.available = False

    def toggle_rain(self):
        self.rain_on = not self.rain_on
        if self.rain_sound:
            if self.rain_on:
                self.rain_sound.play(loops=-1)
            else:
                self.rain_sound.stop()
        return self.rain_on

    def toggle_lofi(self):
        self.lofi_on = not self.lofi_on
        if self.lofi_sound:
            if self.lofi_on:
                self.lofi_sound.play(loops=-1)
            else:
                self.lofi_sound.stop()
        return self.lofi_on

    def stop_all(self):
        if self.available:
            pygame.mixer.stop()