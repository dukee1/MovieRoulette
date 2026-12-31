"""Ticks and the fanfare, generated in code (no audio files)."""
import math
from array import array

import pygame


class Sounds:
    def __init__(self, settings):
        self.settings = settings
        self.tick_sound = self.fanfare_sound = None
        try:
            pygame.mixer.init(44100, -16, 1, 256)
            rate, _, channels = pygame.mixer.get_init()
        except pygame.error:
            return          # no audio device
        self.rate, self.channels = rate, channels
        self.tick_sound = self.make([(1500, 0.025)], decay=220, amplitude=1600)
        self.fanfare_sound = self.make([(523, .12), (659, .12), (784, .12), (1047, .45)], decay=5,
                                       amplitude=5000)

    def make(self, notes, decay, amplitude):
        samples = array("h")
        for frequency, length in notes:
            for i in range(int(self.rate * length)):
                t = i / self.rate
                value = math.sin(2 * math.pi * frequency * t) * math.exp(-decay * t)
                samples.extend([int(value * amplitude)] * self.channels)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, sound):
        if sound and not self.settings["muted"]:
            # squared: makes the quiet end of the slider much easier to adjust
            sound.set_volume(self.settings["level"] ** 2)
            sound.play()

    def tick(self):
        self.play(self.tick_sound)

    def fanfare(self):
        self.play(self.fanfare_sound)
