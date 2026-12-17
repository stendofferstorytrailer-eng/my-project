"""Реки."""

import math

import pygame

from настройки.config import GROUND_Y, H, W
from текстуры import colors as clr


class WaterMixin:
    def draw_rivers_back(self):
        s, cam, t = self.screen, self.cam, self.t
        for rx, rw in self.lv["rivers"]:
            sx = rx - cam
            if sx + rw < 0 or sx > W:
                continue
            top = GROUND_Y + 14
            pygame.draw.rect(s, clr.BANK_FAR, (sx, GROUND_Y, rw, 14))
            pygame.draw.rect(s, clr.WATER, (sx, top, rw, 70))
            pygame.draw.rect(s, clr.WATER_DEEP, (sx, top + 70, rw, H))
            pts = [(sx + wx, top + math.sin(t * 0.06 + (rx + wx) * 0.05) * 2.5) for wx in range(0, rw + 1, 10)]
            pygame.draw.lines(s, clr.WATER_LIGHT, False, pts, 3)
            for i in range(0, rw, 44):
                dx = (i + t * 0.7) % rw
                y = top + 22 + (i // 44 % 3) * 14
                pygame.draw.line(s, clr.WATER_LIGHT, (sx + dx, y), (sx + min(rw, dx + 14), y), 2)

    def draw_rivers_front(self):
        for rx, rw in self.lv["rivers"]:
            sx = rx - self.cam
            if sx + rw < 0 or sx > W:
                continue
            self.screen.blit(self.water_front[rx], (sx, GROUND_Y + 14), (0, 0, rw, H - GROUND_Y - 14))
