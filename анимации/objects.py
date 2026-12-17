"""Флаг и монеты."""

import math

import pygame

from настройки.config import GROUND_Y, W
from текстуры import colors as clr


class ObjectsMixin:
    def draw_flag(self):
        x = self.lv["flag_x"] - self.cam
        if x < -60 or x > W + 60:
            return
        s = self.screen
        pygame.draw.rect(s, (230, 230, 220), (x - 3, GROUND_Y - 190, 6, 190))
        pygame.draw.circle(s, clr.COIN_C, (int(x), GROUND_Y - 192), 7)
        wave = math.sin(self.t * 0.1) * 5
        pygame.draw.polygon(s, clr.HAT, [(x + 3, GROUND_Y - 184), (x + 62, GROUND_Y - 166 + wave), (x + 3, GROUND_Y - 148)])

    def draw_coins(self):
        for cx, cy, taken in self.coins:
            if taken:
                continue
            x = cx - self.cam
            if x < -20 or x > W + 20:
                continue
            y = cy + math.sin(self.t * 0.08 + cx * 0.02) * 3
            w = max(3, abs(math.cos(self.t * 0.07 + cx * 0.01)) * 9)
            pygame.draw.ellipse(self.screen, clr.COIN_DARK, (x - w - 1, y - 11, w * 2 + 2, 22))
            pygame.draw.ellipse(self.screen, clr.COIN_C, (x - w, y - 10, w * 2, 20))
