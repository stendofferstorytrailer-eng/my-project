"""Сборка уровня."""

import pygame

from настройки.config import H
from уровни.levels import LEVELS
from доски.platforms import build_world
from текстуры import colors as clr


class LevelLoaderMixin:
    def load_level(self, idx):
        """Выбирает уровень: применяет цвета темы и берёт (или строит) его мир."""
        self.level_idx = idx
        self.lv = lv = LEVELS[idx]
        vars(clr).update(lv["theme"])
        if idx not in self.cache:
            ground, logs = build_world(lv)
            water = {}
            for rx, rw in lv["rivers"]:
                # ↳ [#вода] полупрозрачная вода переднего плана (3 строки)
                surf = pygame.Surface((rw, H), pygame.SRCALPHA)
                surf.fill(lv["theme"]["WATER_FRONT"])
                water[rx] = surf
            self.cache[idx] = {
                "ground": ground, "logs": logs, "water": water,
                # ↳ [#фон] небо и деревья для кэша (3 строки)
                "sky": self.make_sky(lv),
                "far": self.make_trees(0.35, 150, 220, 70, 120, lv["level_len"]),
                "near": self.make_trees(0.65, 200, 320, 110, 190, lv["level_len"]),
            }
        c = self.cache[idx]
        self.ground, self.logs, self.water_front = c["ground"], c["logs"], c["water"]
        self.sky, self.far_trees, self.near_trees = c["sky"], c["far"], c["near"]
