"""Игрок."""

import math

import pygame

from настройки.config import ACCEL, COYOTE, FRICTION, GRAV, GROUND_Y, JUMP_V, MAX_FALL, PH, PW, RUN
from текстуры import colors as clr


class Player:
    def __init__(self, x, level_len):
        self.level_len = level_len
        self.reset(x)
    def reset(self, x):
        self.x, self.y = float(x), float(GROUND_Y - PH)
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.ground_seg = None
        self.coyote = 0
        self.buffer = 0
        self.jumped = False     # Game по этому флагу включает звук прыжка
        self.facing = 1
    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), PW, PH)
    def update(self, keys, jump_held, ground, logs):
        move = int(bool(keys[pygame.K_RIGHT] or keys[pygame.K_d])) - \
               int(bool(keys[pygame.K_LEFT] or keys[pygame.K_a]))
        # прыжок: «койот» и буфер нажатия делают управление мягче
        self.coyote = COYOTE if self.on_ground else max(0, self.coyote - 1)
        self.buffer = max(0, self.buffer - 1)
        if self.buffer and self.coyote:
            self.vy = JUMP_V
            self.jumped = True
            self.buffer = self.coyote = 0
            self.on_ground = False
        # бег
        if move:
            self.vx = max(-RUN, min(RUN, self.vx + move * ACCEL))
            self.facing = move
        else:
            self.vx *= FRICTION if self.on_ground else 0.95
            if abs(self.vx) < 0.1:
                self.vx = 0.0
        # по горизонтали сталкиваемся только с берегом
        self.x = max(0.0, min(self.level_len - PW, self.x + self.vx))
        r = self.rect
        for g in ground:
            if r.colliderect(g):
                self.x = g.left - PW if self.vx > 0 else g.right
                self.vx = 0.0
                r = self.rect
        # гравитация; если кнопку отпустили, прыжок обрывается раньше
        grav = GRAV * 2.2 if (self.vy < 0 and not jump_held) else GRAV
        self.vy = min(self.vy + grav, MAX_FALL)
        prev_bottom = self.y + PH
        self.y += self.vy
        r = self.rect
        for g in ground:
            if r.colliderect(g):
                self.y = g.top - PH if self.vy > 0 else g.bottom
                self.vy = 0.0
                r = self.rect
        if self.vy >= 0:  # брёвна — платформы, на них запрыгивают сверху
            for l in logs:
                if r.colliderect(l) and prev_bottom <= l.top + 2:
                    self.y = l.top - PH
                    self.vy = 0.0
                    r = self.rect
        # стоим ли мы на чём-то
        self.on_ground, self.ground_seg = False, None
        if self.vy >= 0:
            foot = pygame.Rect(int(self.x), int(self.y) + PH, PW, 3)
            for g in ground:
                if foot.colliderect(g):
                    self.on_ground, self.ground_seg = True, g
                    break
            if not self.on_ground:
                for l in logs:
                    if foot.colliderect(l) and self.y + PH <= l.top + 3:
                        self.on_ground = True
                        break


class PlayerDrawMixin:
    def draw_player(self):
        p, s = self.player, self.screen
        x, y = int(p.x - self.cam), int(p.y)
        if p.on_ground and abs(p.vx) > 0.5:
            swing = int(math.sin(self.t * 0.4) * 6)
        else:
            swing = 0 if p.on_ground else 5
        pygame.draw.rect(s, clr.SHOE, (x + 3 + swing, y + 37, 11, 7), border_radius=3)
        pygame.draw.rect(s, clr.SHOE, (x + 14 - swing, y + 37, 11, 7), border_radius=3)
        pygame.draw.rect(s, clr.PANTS, (x + 4 + swing // 2, y + 28, 9, 11))
        pygame.draw.rect(s, clr.PANTS, (x + 15 - swing // 2, y + 28, 9, 11))
        pygame.draw.rect(s, clr.SHIRT, (x + 3, y + 16, 22, 15), border_radius=4)
        pygame.draw.rect(s, clr.PANTS, (x + 3, y + 25, 22, 8), border_radius=3)
        pygame.draw.circle(s, clr.SKIN, (x + 14, y + 11), 10)
        pygame.draw.rect(s, clr.HAT, (x + 3, y, 22, 8), border_radius=4)
        brim_x = x + 14 if p.facing > 0 else x - 2
        pygame.draw.rect(s, clr.HAT, (brim_x, y + 6, 16, 4), border_radius=2)
        pygame.draw.circle(s, clr.INK, (x + 14 + 4 * p.facing, y + 12), 2)
