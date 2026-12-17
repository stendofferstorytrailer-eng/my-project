"""Жуки."""

import pygame

from настройки.config import GROUND_Y, W
from текстуры import colors as clr


class Bug:
    w, h = 34, 26
    def __init__(self, x, lo, hi, speed=1.3):
        self.x, self.lo, self.hi = float(x), lo, hi
        self.speed = speed
        self.y = GROUND_Y - self.h
        self.dir = -1
        self.dead = 0
    @property
    def rect(self):
        return pygame.Rect(int(self.x), self.y, self.w, self.h)
    def update(self):
        if self.dead:
            self.dead += 1
            return
        self.x += self.dir * self.speed
        if self.x < self.lo or self.x + self.w > self.hi:
            self.dir *= -1


class BugsDrawMixin:
    def draw_bugs(self):
        s = self.screen
        for b in self.bugs:
            x, y = b.x - self.cam, b.y
            if x < -50 or x > W + 50:
                continue
            if b.dead:
                pygame.draw.ellipse(s, clr.BUG_DARK, (x, y + b.h - 9, b.w, 9))
                continue
            step = 3 if (self.t // 8) % 2 else -3
            pygame.draw.rect(s, clr.SHOE, (x + 5 + step, y + b.h - 6, 8, 6))
            pygame.draw.rect(s, clr.SHOE, (x + b.w - 13 - step, y + b.h - 6, 8, 6))
            pygame.draw.ellipse(s, clr.BUG_C, (x, y, b.w, b.h + 4))
            pygame.draw.ellipse(s, clr.BUG_DARK, (x + 8, y + 2, 8, 9))
            pygame.draw.ellipse(s, clr.BUG_DARK, (x + 20, y + 4, 7, 8))
            ex = x + (b.w - 14 if b.dir > 0 else 4)
            pygame.draw.circle(s, (255, 255, 255), (int(ex + 5), int(y + 14)), 5)
            pygame.draw.circle(s, clr.INK, (int(ex + 5 + b.dir * 2), int(y + 14)), 2)
