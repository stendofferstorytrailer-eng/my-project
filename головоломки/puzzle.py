"""Руны, кристаллы, ворота."""

import math

import pygame

from настройки.config import GATE_H, GATE_W, GROUND_Y, W
from текстуры import colors as clr


class PuzzleMixin:
    def say(self, text, frames=150):
        self.msg, self.msg_t = text, frames

    def gate_rect(self):
        gh = self.lv.get("gate_h", GATE_H)
        return pygame.Rect(self.lv["gate_x"], GROUND_Y - int(gh * (1 - self.gate_open)),
                           GATE_W, int(gh * (1 - self.gate_open)))

    def solid_ground(self):
        """Земля для столкновений; пока ворота закрыты, они тоже стена."""
        return self.ground + [self.gate_rect()] if self.gate_open < 0.95 else self.ground

    def update_puzzle(self, pr):
        if self.msg_t:
            self.msg_t -= 1
        if self.gate_open > 0:                      # ворота плавно уходят в землю
            self.gate_open = min(1.0, self.gate_open + 1 / 90)
            return
        if "crystals" in self.lv:
            self.update_crystals(pr)
            return
        self.rune_cd = max(0, self.rune_cd - 1)
        if self.rune_cd:
            return
        runes, order = self.lv["runes"], self.lv["rune_order"]
        for i, (rx, color) in enumerate(runes):
            if i in self.rune_prog or not pr.colliderect(pygame.Rect(rx - 18, GROUND_Y - 70, 36, 70)):
                continue
            self.rune_cd = 25
            if i == order[len(self.rune_prog)]:
                self.rune_prog.append(i)
                self.play(f"ding{len(self.rune_prog) - 1}")
                self.burst(rx, GROUND_Y - 34, [color, (255, 255, 255)], 10, 4)
                if len(self.rune_prog) == len(order):
                    self.gate_open = 0.001
                    self.play("gate")
                    self.say("Ворота открылись!")
            else:
                self.rune_prog = []
                self.play("wrong")
                self.say(self.lv.get("wrong", "Не тот порядок. Смотри на табличку!"))
                if self.lv.get("bounce"):   # отбрасываем назад, чтобы руны нельзя было пройти насквозь
                    self.player.vx, self.player.vy = -8.0, -5.0
            break

    def update_crystals(self, pr):
        """Головоломка уровня 2: собери все кристаллы — ворота откроются."""
        crystals = self.lv["crystals"]
        for i, (cx, cy) in enumerate(crystals):
            if self.crystal_got[i]:
                continue
            if abs(pr.centerx - cx) < 26 and abs(pr.centery - cy) < 36:
                self.crystal_got[i] = True
                n = sum(self.crystal_got)
                self.play(f"ding{n - 1}")
                self.burst(cx, cy, [clr.CRYSTAL, (255, 255, 255)], 12, 4)
                if n == len(crystals):
                    self.gate_open = 0.001
                    self.play("gate")
                    self.say("Ворота открылись!")
                else:
                    self.say(f"Кристалл {n} из {len(crystals)}", 90)

    def draw_gem(self, x, y, size, lit=True):
        """Кристалл-ромбик (lit=False — тёмное гнездо)."""
        pts = [(x, y - size * 1.3), (x + size, y), (x, y + size * 1.3), (x - size, y)]
        pygame.draw.polygon(self.screen, clr.CRYSTAL if lit else (50, 52, 60), pts)
        if lit:
            pygame.draw.polygon(self.screen, (230, 252, 255),
                                [(x, y - size * 1.3), (x + size * 0.45, y - size * 0.1), (x, y)])
        pygame.draw.polygon(self.screen, clr.INK, pts, 2)

    def draw_puzzle(self):
        s, cam, t, lv = self.screen, self.cam, self.t, self.lv
        runes, order = lv.get("runes", []), lv.get("rune_order", [])
        crystals = lv.get("crystals")
        n = len(crystals) if crystals else len(order)
        # ворота
        r = self.gate_rect()
        gx = r.x - cam
        if r.h > 0 and -60 < gx < W + 60:
            pygame.draw.rect(s, clr.STONE, (gx, r.y, r.w, r.h))
            pygame.draw.rect(s, clr.STONE_DARK, (gx, r.y, r.w, r.h), 3)
            for yy in range(r.bottom - 28, r.y, -28):
                pygame.draw.line(s, clr.STONE_DARK, (gx, yy), (gx + r.w, yy), 2)
            if r.h > 90:   # гнёзда замка в порядке рун
                if crystals:
                    for k in range(n):
                        self.draw_gem(int(gx + r.w / 2), r.y + 34 + k * 30, 8, self.crystal_got[k])
                for k, idx in enumerate(order):
                    lit = k < len(self.rune_prog)
                    c = runes[idx][1] if lit else (50, 52, 60)
                    pygame.draw.circle(s, c, (int(gx + r.w / 2), r.y + 30 + k * 26), 8)
                    pygame.draw.circle(s, clr.INK, (int(gx + r.w / 2), r.y + 30 + k * 26), 8, 2)
        # табличка с порядком
        sx = lv["sign_x"] - cam
        if -100 < sx < W + 100:
            bw = 30 * n + 10
            pygame.draw.rect(s, clr.TRUNK, (sx - 3, GROUND_Y - 70, 6, 70))
            board = pygame.Rect(sx - bw // 2, GROUND_Y - 124, bw, 56)
            pygame.draw.rect(s, clr.LOG_C, board, border_radius=6)
            pygame.draw.rect(s, clr.LOG_RING, board, 3, border_radius=6)
            if crystals:
                for k in range(n):
                    self.draw_gem(int(sx - 15 * (n - 1) + k * 30), GROUND_Y - 96, 8, self.crystal_got[k])
            for k, idx in enumerate(order):
                cx = int(sx - 15 * (n - 1) + k * 30)
                done = k < len(self.rune_prog)
                pygame.draw.circle(s, runes[idx][1], (cx, GROUND_Y - 100), 10)
                pygame.draw.circle(s, (255, 255, 255) if done else clr.INK, (cx, GROUND_Y - 100), 10, 3)
                if n > 1:   # номера нужны, только если рун несколько
                    img = self.font(22).render(str(k + 1), True, clr.INK)
                    s.blit(img, img.get_rect(center=(cx, GROUND_Y - 78)))
        # кристаллы (парят и поблёскивают)
        for i, (cx, cy) in enumerate(crystals or []):
            x = cx - cam
            if self.crystal_got[i] or x < -40 or x > W + 40:
                continue
            bob = math.sin(t * 0.07 + i) * 5
            glow = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*clr.CRYSTAL, 60), (40, 40), int(30 + math.sin(t * 0.1 + i) * 4))
            s.blit(glow, (x - 40, cy + bob - 40))
            self.draw_gem(int(x), int(cy + bob), 13)
        # руны
        for i, (rx, color) in enumerate(runes):
            x = rx - cam
            if x < -40 or x > W + 40:
                continue
            lit = i in self.rune_prog
            pygame.draw.rect(s, clr.STONE_DARK, (x - 17, GROUND_Y - 16, 34, 16), border_radius=3)
            pygame.draw.rect(s, clr.STONE, (x - 13, GROUND_Y - 24, 26, 10), border_radius=3)
            c = color if lit else tuple(v // 3 for v in color)
            if lit:
                glow = pygame.Surface((70, 70), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*color, 80), (35, 35), int(26 + math.sin(t * 0.1) * 4))
                s.blit(glow, (x - 35, GROUND_Y - 59))
            pygame.draw.circle(s, c, (int(x), GROUND_Y - 36), 12)
            pygame.draw.circle(s, (255, 255, 255) if lit else clr.INK, (int(x), GROUND_Y - 36), 12, 2)
