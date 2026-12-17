"""Частицы и светлячки."""

import math

import pygame

from настройки.config import GROUND_Y, W


class AnimationsMixin:
    def burst(self, x, y, colors, n=14, up=6.0):
        for i in range(n):
            a = -math.pi / 2 + (i / n - 0.5) * 2.4
            sp = up * (0.5 + (i * 37 % 10) / 10)
            self.particles.append([x, y, math.cos(a) * sp, math.sin(a) * sp, 40, colors[i % len(colors)]])

    def draw_fireflies(self):
        s, t, cam = self.screen, self.t, self.cam
        for i in range(24):
            x = (i * 397 + math.sin(t * 0.012 + i) * 40 - cam * 0.8) % (W + 120) - 60
            y = GROUND_Y - 30 - (i * 53) % 230 + math.sin(t * 0.03 + i * 2) * 14
            if math.sin(t * 0.05 + i * 1.7) > -0.4:
                s.blit(self.glow, (x - 9, y - 9))
                pygame.draw.circle(s, (214, 246, 130), (int(x), int(y)), 2)
