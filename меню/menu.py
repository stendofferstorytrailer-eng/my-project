"""Меню, пауза, победа."""

import pygame

from настройки.config import H, W
from уровни.levels import LEVELS
from текстуры import colors as clr


class MenuMixin:
    def draw_overlay(self, title, line):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((12, 32, 28, 175))
        self.screen.blit(veil, (0, 0))
        self.text(title, 76, clr.COIN_C, (W // 2, H // 2 - 150), True)
        self.text(line, 34, (255, 255, 255), (W // 2, H // 2 - 95), True)
        self.draw_menu()

    def draw_title_screen(self):
        """Главное меню: за кнопками плавно ездит фон выбранного уровня."""
        span = 2600
        pos = (self.t * 1.2) % (2 * span)
        self.cam = pos if pos < span else 2 * span - pos
        self.draw_background()
        self.draw_rivers_back()
        self.draw_ground()
        self.draw_logs()
        self.draw_rivers_front()
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((12, 32, 28, 90))
        self.screen.blit(veil, (0, 0))
        self.text("Лесной прыгун", 112, clr.COIN_C, (W // 2, 105), True)
        self.text("Выбери уровень", 40, (255, 255, 255), (W // 2, 175), True)
        self.draw_menu()
        for i, r in enumerate(self.menu_rects()[:len(LEVELS)]):
            best = self.best[i]
            label = f"Рекорд: {best}" if best else "ещё не пройден"
            self.text(label, 26, (255, 255, 255), (r.right + 18, r.centery - 9))
        self.text("↑ ↓ / мышь — выбор    Enter — старт    M — музыка    Esc — выход",
                  26, (255, 255, 255), (W // 2, H - 30), True)

    def start_level(self, idx):
        self.load_level(idx)
        self.new_game()

    def to_menu(self):
        self.state = "menu"
        self.menu_sel = self.level_idx
        self.respawn_wait = 0
        self.t = 0

    def menu_items(self):
        """Кнопки меню: (подпись, действие). Зависят от того, где мы сейчас."""
        if self.state == "menu":
            items = [(f"Уровень {i + 1}: {lv['name']}", lambda i=i: self.start_level(i))
                     for i, lv in enumerate(LEVELS)]
            items.append(("Выход", self.quit))
            return items
        items = [("Рестарт", self.new_game), ("В меню", self.to_menu), ("Выход", self.quit)]
        if self.state == "paused":
            items.insert(0, ("Продолжить", self.resume))
        elif self.state == "win" and self.level_idx + 1 < len(LEVELS):
            items.insert(0, ("Следующий уровень", lambda: self.start_level(self.level_idx + 1)))
        return items

    def resume(self):
        self.state = "play"

    def menu_rects(self):
        main = self.state == "menu"
        n = len(self.menu_items())
        bw, bh, gap = (440 if main else 300), 54, (16 if main else 14)
        top = 235 if main else H // 2 - 50
        return [pygame.Rect(W // 2 - bw // 2, top + i * (bh + gap), bw, bh) for i in range(n)]

    def draw_menu(self):
        for i, ((label, _), r) in enumerate(zip(self.menu_items(), self.menu_rects())):
            chosen = i == self.menu_sel
            pygame.draw.rect(self.screen, clr.COIN_C if chosen else (30, 74, 62), r, border_radius=12)
            pygame.draw.rect(self.screen, (255, 255, 255) if chosen else clr.GRASS, r, 3, border_radius=12)
            img = self.font(38).render(label, True, clr.INK if chosen else (255, 255, 255))
            self.screen.blit(img, img.get_rect(center=r.center))

    def menu_event(self, e):
        """Управление меню: стрелки/W/S и Enter, либо мышь."""
        items = self.menu_items()
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_DOWN, pygame.K_s):
                self.menu_sel = (self.menu_sel + 1) % len(items)
            elif e.key in (pygame.K_UP, pygame.K_w):
                self.menu_sel = (self.menu_sel - 1) % len(items)
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                items[self.menu_sel][1]()
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.menu_rects()):
                if r.collidepoint(e.pos):
                    self.menu_sel = i
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(self.menu_rects()):
                if r.collidepoint(e.pos):
                    self.menu_sel = i
                    items[i][1]()
                    break
        # в главном меню фон показывает уровень, на который наведён выбор
        if self.state == "menu" and self.menu_sel < len(LEVELS) and self.menu_sel != self.level_idx:
            self.load_level(self.menu_sel)
