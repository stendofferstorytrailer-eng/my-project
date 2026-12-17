"""Земля и брёвна."""

import pygame

from настройки.config import GROUND_Y, H, LOG_H, LOG_W, W
from текстуры import colors as clr


def build_world(lv):
    """Куски земли между реками и брёвна."""
    ground, x = [], 0
    for rx, rw in lv["rivers"]:
        ground.append(pygame.Rect(x, GROUND_Y, rx - x, H - GROUND_Y + 300))
        x = rx + rw
    ground.append(pygame.Rect(x, GROUND_Y, lv["level_len"] - x, H - GROUND_Y + 300))
    logs = [pygame.Rect(lx, GROUND_Y - lh, LOG_W, LOG_H) for lx, lh in lv["logs"]]
    return ground, logs


class PlatformsMixin:
    def draw_ground(self):
        s, cam = self.screen, self.cam
        for g in self.ground:
            sx = g.left - cam
            if sx + g.width < 0 or sx > W:
                continue
            pygame.draw.rect(s, clr.DIRT, (sx, GROUND_Y, g.width, H - GROUND_Y))
            pygame.draw.rect(s, clr.GRASS, (sx, GROUND_Y, g.width, 12))
            pygame.draw.rect(s, clr.GRASS_DARK, (sx, GROUND_Y + 12, g.width, 5))
            lo = int(max(g.left, cam)) // 40 * 40
            hi = int(min(g.right, cam + W))
            for wx in range(lo, hi, 40):
                if wx < g.left or wx > g.right - 8:
                    continue
                x = wx - cam
                pygame.draw.polygon(s, clr.GRASS_DARK, [(x, GROUND_Y), (x + 5, GROUND_Y - 7), (x + 10, GROUND_Y)])
                px = x + (wx * 13) % 30
                py = GROUND_Y + 28 + (wx * 7) % 70
                pygame.draw.ellipse(s, clr.DIRT_DARK, (px, py, 14, 8))

    def draw_logs(self):
        for l in self.logs:
            x = l.x - self.cam
            if x + l.w < 0 or x > W:
                continue
            pygame.draw.rect(self.screen, clr.LOG_C, (x, l.y, l.w, l.h), border_radius=9)
            pygame.draw.rect(self.screen, clr.LOG_RING, (x + 2, l.y + 3, l.w - 4, 4), border_radius=2)
            pygame.draw.ellipse(self.screen, clr.LOG_RING, (x - 2, l.y + 1, 14, l.h - 2))
            pygame.draw.ellipse(self.screen, clr.TRUNK, (x + 2, l.y + 5, 6, l.h - 10), 1)
