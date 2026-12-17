"""Небо, холмы, ёлки."""

import math
import random

import pygame

from настройки.config import GROUND_Y, H, W
from текстуры import colors as clr


class BackgroundMixin:
    def make_sky(self, lv):
        s = pygame.Surface((W, H))
        for y in range(H):
            k = y / H
            c = tuple(int(clr.SKY_TOP[i] + (clr.SKY_BOT[i] - clr.SKY_TOP[i]) * k) for i in range(3))
            pygame.draw.line(s, c, (0, y), (W, y))
        if lv["theme"]["NIGHT"]:                       # звёзды и луна
            rng = random.Random(11)
            for _ in range(110):
                b = rng.randint(150, 255)
                pos = (rng.randrange(W), rng.randrange(int(H * 0.62)))
                pygame.draw.circle(s, (b, b, 255), pos, rng.choice((1, 1, 2)))
            mx, my = W - 150, 92
            glow = pygame.Surface((220, 220), pygame.SRCALPHA)
            for r, a in ((100, 14), (76, 22), (54, 34)):
                pygame.draw.circle(glow, (230, 235, 255, a), (110, 110), r)
            s.blit(glow, (mx - 110, my - 110))
            pygame.draw.circle(s, (240, 238, 214), (mx, my), 34)
            pygame.draw.circle(s, (224, 222, 196), (mx - 10, my + 8), 7)
            pygame.draw.circle(s, (224, 222, 196), (mx + 12, my - 12), 5)
        return s

    def make_trees(self, factor, hmin, hmax, step_min, step_max, level_len):
        trees, x, seed = [], 0, 7
        span = level_len * factor + W + 200
        while x < span:
            seed = (seed * 1103515245 + 12345) % 2147483648
            h = hmin + seed % (hmax - hmin)
            seed = (seed * 1103515245 + 12345) % 2147483648
            x += step_min + seed % (step_max - step_min)
            trees.append((x, h))
        return trees

    def draw_pine(self, x, base, h, color):
        s = self.screen
        pygame.draw.rect(s, clr.TRUNK, (int(x - 4), int(base - h * 0.16), 8, int(h * 0.16)))
        for i in range(3):
            top = base - h * 0.9 + i * h * 0.24
            bw = h * 0.45 * (0.55 + 0.22 * i)
            pygame.draw.polygon(s, color, [(x, top), (x - bw / 2, top + h * 0.42), (x + bw / 2, top + h * 0.42)])

    def draw_background(self):
        s, cam = self.screen, self.cam
        s.blit(self.sky, (0, 0))
        # дальние холмы
        pts = [(0, H)]
        for x in range(0, W + 24, 24):
            wx = x + cam * 0.15
            pts.append((x, 300 + math.sin(wx * 0.004) * 42 + math.sin(wx * 0.011) * 18))
        pts.append((W, H))
        pygame.draw.polygon(s, clr.HILL, pts)
        for trees, factor, color in ((self.far_trees, 0.35, clr.TREE_FAR), (self.near_trees, 0.65, clr.TREE_NEAR)):
            for tx, th in trees:
                sx = tx - cam * factor
                if -80 < sx < W + 80:
                    self.draw_pine(sx, GROUND_Y + 4, th, color)
        if clr.NIGHT:
            self.draw_fireflies()
