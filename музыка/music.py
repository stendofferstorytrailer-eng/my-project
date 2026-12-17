"""Фоновая музыка."""

import array
import math

import pygame


MUSIC_VOLUME = 0.35      # громкость музыки (0..1), чтобы она не заглушала звуки игры


def render_music(rate):
    """Спокойная лесная мелодия, которую считает код: пэд, бас и «музыкальная шкатулка».
    Возвращает список сэмплов (-1..1) длиной ровно в целое число тактов.
    Хвосты нот переходят через конец в начало, поэтому цикл звучит без щелчка.
    """
    bpm = 84
    beat = 60.0 / bpm
    bar = 4 * beat
    # аккорды: C  Am  F  G  |  C  Em  F  G   (по такту на аккорд)
    prog = [(0, (0, 4, 7)), (9, (0, 3, 7)), (5, (0, 4, 7)), (7, (0, 4, 7)),
            (0, (0, 4, 7)), (4, (0, 3, 7)), (5, (0, 4, 7)), (7, (0, 4, 7))]
    # мелодия по тактам: (доля, ступень от тоники в полутонах, длина в долях)
    pent = [0, 2, 4, 7, 9]  # мажорная пентатоника: любая нота звучит мягко
    melody = [
        [(0, 12, 1.5), (1.5, 16, 0.5), (2, 19, 1.0), (3, 16, 1.0)],
        [(0, 21, 1.5), (1.5, 19, 0.5), (2, 16, 1.0), (3, 12, 1.0)],
        [(0, 17, 1.0), (1, 21, 1.0), (2, 24, 1.5), (3.5, 21, 0.5)],
        [(0, 19, 2.0), (2, 14, 1.0), (3, 16, 1.0)],
        [(0, 16, 1.0), (1, 19, 1.0), (2, 24, 1.5), (3.5, 19, 0.5)],
        [(0, 23, 1.5), (1.5, 19, 0.5), (2, 16, 1.0), (3, 19, 1.0)],
        [(0, 21, 1.0), (1, 17, 1.0), (2, 21, 1.0), (3, 24, 1.0)],
        [(0, 19, 1.5), (1.5, 16, 0.5), (2, 14, 1.0), (3, 12, 1.0)],
    ]
    base = 48 - 12   # C3 (MIDI 48) минус октава: опорная нота для баса
    total = int(rate * bar * len(prog))
    buf = [0.0] * total
    def hz(midi):
        return 440.0 * 2 ** ((midi - 69) / 12)
    def add(start, dur, midi, amp, kind):
        f = hz(midi)
        n = int(rate * dur)
        i0 = int(rate * start)
        for i in range(n):
            t = i / rate
            if kind == "pad":      # медленное нарастание и затухание
                env = min(1.0, t / 0.5) * min(1.0, (dur - t) / 0.6)
                v = math.sin(2 * math.pi * f * t) + 0.25 * math.sin(4 * math.pi * f * 1.003 * t)
            elif kind == "bass":
                env = min(1.0, t / 0.03) * math.exp(-t * 2.2)
                v = math.sin(2 * math.pi * f * t)
            else:                  # шкатулка: звонкая атака и долгий затухающий хвост
                env = min(1.0, t / 0.005) * math.exp(-t * 3.2)
                v = (math.sin(2 * math.pi * f * t)
                     + 0.35 * math.sin(4 * math.pi * f * t) * math.exp(-t * 4)
                     + 0.12 * math.sin(6 * math.pi * f * t) * math.exp(-t * 8))
            buf[(i0 + i) % total] += v * env * amp
    for b, (root, chord) in enumerate(prog):
        t0 = b * bar
        for k in chord:                                  # пэд: аккорд на весь такт
            add(t0, bar * 1.05, 60 + root + k, 0.07, "pad")
        add(t0, 2 * beat, base + 12 + root, 0.30, "bass")           # бас на 1 и 3 доли
        add(t0 + 2 * beat, 2 * beat, base + 12 + root + chord[2] - (12 if chord[2] > 6 else 0), 0.20, "bass")
        for off, step, length in melody[b]:              # мелодия
            add(t0 + off * beat, max(length, 1.5) * beat * 1.6, 60 + step, 0.16, "bell")
        for j in range(8):                               # тихие арпеджио-«искры» между нотами
            if j % 2 == 1:
                k = chord[(j // 2) % 3]
                add(t0 + j * beat / 2, beat, 72 + root + k, 0.035, "bell")
    # лёгкая мягкость: сглаживаем верха, затем нормируем
    out, y = [], 0.0
    for v in buf:
        y += 0.55 * (v - y)
        out.append(y)
    peak = max(1e-9, max(abs(v) for v in out))
    return [v / peak * 0.9 for v in out]


def synth_music():
    """Фоновая музыка как pygame.mixer.Sound. Без звукового устройства вернёт None."""
    init = pygame.mixer.get_init()
    if not init:
        return None
    freq, fmt, channels = init
    if fmt != -16:
        return None
    data = array.array("h")
    for s in render_music(freq):
        v = int(max(-1.0, min(1.0, s)) * 32767)
        for _ in range(channels):
            data.append(v)
    return pygame.mixer.Sound(buffer=data.tobytes())


class MusicMixin:
    def sync_music(self):
        """Музыка: M — вкл/выкл, на паузе замирает, на экране конца игры тише."""
        ch = self.music_ch
        if ch is None:
            return
        if self.state == "paused" or not self.music_on:
            ch.pause()
            return
        ch.unpause()
        ch.set_volume(MUSIC_VOLUME * (0.5 if self.state in ("win", "lose") else 1.0))
