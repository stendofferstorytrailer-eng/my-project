"""Звуки игры."""

import array
import math
import random

import pygame


SOUND_RATE = 22050


def synth_sounds():
    """Делает звуки из математики: шаг, прыжок, всплеск. Без аудиофайлов.
    Если звуковое устройство недоступно, возвращает пустой словарь,
    и игра просто идёт без звука.
    """
    init = pygame.mixer.get_init()
    if not init:
        return {}
    freq, fmt, channels = init
    if fmt != -16:
        return {}
    rng = random.Random(3)
    def normalize(samples):
        peak = max(1e-9, max(abs(s) for s in samples))
        return [s / peak for s in samples]
    def noise(dur, cutoff, decay):
        """Шум, из которого убраны верха (cutoff меньше — глуше), затухающий по времени."""
        out, y = [], 0.0
        for i in range(int(freq * dur)):
            y += cutoff * (rng.uniform(-1, 1) - y)
            out.append(y * math.exp(-(i / freq) * decay))
        return normalize(out)
    def sweep(dur, f0, f1):
        """Тон, у которого высота плавно идёт от f0 к f1."""
        n = int(freq * dur)
        out, phase = [], 0.0
        for i in range(n):
            k = i / n
            phase += 2 * math.pi * (f0 + (f1 - f0) * k) / freq
            out.append(math.sin(phase) * (1 - k) ** 0.7)
        return out
    def build(samples, volume):
        data = array.array("h")
        for s in samples:
            v = int(max(-1.0, min(1.0, s)) * volume * 32767)
            for _ in range(channels):
                data.append(v)
        return pygame.mixer.Sound(buffer=data.tobytes())
    def tone(dur, f, decay):
        """Звонкая нота, быстро затухающая."""
        return [(math.sin(2 * math.pi * f * i / freq) + 0.4 * math.sin(4 * math.pi * f * i / freq))
                * math.exp(-(i / freq) * decay) for i in range(int(freq * dur))]
    gate = noise(0.9, 0.06, 1.5)
    for i, v in enumerate(sweep(0.9, 70, 45)):   # низкий гул ворот
        gate[i] += v * 0.9
    splash = noise(0.6, 0.35, 5.0)
    for i, s in enumerate(sweep(0.3, 220, 90)):   # «бульк» поверх шума
        splash[i] += s * 0.8
    return {
        "step": build(noise(0.07, 0.18, 40.0), 0.30),
        "jump": build(sweep(0.18, 320, 760), 0.30),
        "splash": build(normalize(splash), 0.50),
        "ding0": build(normalize(tone(0.6, 523, 5)), 0.40),     # до-ми-соль: три руны
        "ding1": build(normalize(tone(0.6, 659, 5)), 0.40),
        "ding2": build(normalize(tone(0.9, 784, 4)), 0.40),
        "ding3": build(normalize(tone(0.9, 1047, 4)), 0.40),
        "wrong": build(sweep(0.3, 220, 110), 0.35),
        "gate": build(normalize(gate), 0.55),
    }


class SoundMixin:
    def play(self, name):
        sound = self.sounds.get(name)
        if sound:
            sound.play()
