"""Тексты и верхняя панель."""

import pygame

from настройки.config import FPS, H, W
from текстуры import colors as clr


class UIMixin:
    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.Font(None, size)
        return self.fonts[size]

    def text(self, s, size, color, pos, center=False):
        f = self.font(size)
        shadow = f.render(s, True, clr.INK)
        img = f.render(s, True, color)
        r = img.get_rect()
        if center:
            r.center = pos
        else:
            r.topleft = pos
        self.screen.blit(shadow, (r.x + 2, r.y + 2))
        self.screen.blit(img, r)
        return r

    def draw_heart(self, x, y, size):
        s = self.screen
        r = size // 2
        pygame.draw.circle(s, clr.HAT, (x + r, y + r), r)
        pygame.draw.circle(s, clr.HAT, (x + 3 * r, y + r), r)
        pygame.draw.polygon(s, clr.HAT, [(x, y + r + 1), (x + 4 * r, y + r + 1), (x + 2 * r, y + 4 * r)])

    def draw_hud(self):
        s = self.screen
        for i in range(self.lives):
            self.draw_heart(18 + i * 34, 16, 12)
        pygame.draw.ellipse(s, clr.COIN_DARK, (18, 52, 20, 24))
        pygame.draw.ellipse(s, clr.COIN_C, (21, 54, 14, 20))
        self.text(f"{self.got} / {len(self.coins)}", 32, (255, 255, 255), (48, 55))
        secs = self.play_frames // FPS
        self.text(f"{secs // 60}:{secs % 60:02d}", 32, (255, 255, 255), (W - 80, 18))
        self.text(f"Очки {self.score}", 32, (255, 255, 255), (W // 2, 76), True)
        bx, bw = W // 2 - 110, 220
        pygame.draw.rect(s, clr.INK, (bx, 20, bw, 8), border_radius=4)
        prog = max(0.0, min(1.0, self.player.x / self.lv["flag_x"]))
        pygame.draw.rect(s, clr.GRASS, (bx, 20, int(bw * prog), 8), border_radius=4)
        pygame.draw.circle(s, clr.HAT, (bx + int(bw * prog), 24), 7)
        self.text(self.lv["name"], 24, (255, 255, 255), (W // 2, 46), True)
        if self.msg_t:
            self.text(self.msg, 34, (255, 255, 255), (W // 2, 120), True)
        elif self.gate_open == 0 and self.lv["sign_x"] - 450 < self.player.x < self.lv["gate_x"]:
            hint = self.lv.get("hint", "Зажги руны в порядке, как на табличке")
            if "crystals" in self.lv:
                hint += f"  ({sum(self.crystal_got)} / {len(self.crystal_got)})"
            self.text(hint, 30, (255, 255, 255), (W // 2, 120), True)
        if self.t < 360:
            self.text("← → бег    Пробел — прыжок (держи — выше)    E — пауза", 30, (255, 255, 255), (W // 2, H - 40), True)
        else:
            self.text("E — пауза   M — музыка", 26, (255, 255, 255), (W - 240, 86))
