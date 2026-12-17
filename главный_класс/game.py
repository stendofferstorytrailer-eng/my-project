"""Класс Game: логика кадра и главный цикл."""

import sys

import pygame

from настройки.config import BUFFER, FPS, GROUND_Y, H, PH, PW, W
from враги.bug import Bug
from уровни.levels import LEVELS
from музыка.music import MUSIC_VOLUME, synth_music
from игрок.player import Player
from звуки.sounds import SOUND_RATE, synth_sounds
from монеты.coins import build_coins
from текстуры import colors as clr
from загрузка_уровня.level_loader import LevelLoaderMixin
from фон.background import BackgroundMixin
from головоломки.puzzle import PuzzleMixin
from анимации.animations import AnimationsMixin
from анимации.objects import ObjectsMixin
from вода.water import WaterMixin
from доски.platforms import PlatformsMixin
from игрок.player import PlayerDrawMixin
from враги.bug import BugsDrawMixin
from интерфейс.ui import UIMixin
from меню.menu import MenuMixin
from звуки.sounds import SoundMixin
from музыка.music import MusicMixin


class Game(
    LevelLoaderMixin,
    BackgroundMixin,
    PuzzleMixin,
    AnimationsMixin,
    ObjectsMixin,
    WaterMixin,
    PlatformsMixin,
    PlayerDrawMixin,
    BugsDrawMixin,
    UIMixin,
    MenuMixin,
    SoundMixin,
    MusicMixin,
):
    def __init__(self):
        pygame.mixer.pre_init(SOUND_RATE, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Лесной прыгун")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        self.fonts = {}
        try:
            # ↳ [#звуки] создание звуков
            self.sounds = synth_sounds()
        except pygame.error:
            self.sounds = {}
        self.music_on = True
        self.music_ch = None
        try:
            # ↳ [#музыка] запуск музыки — 5 строк ниже
            pygame.mixer.set_reserved(1)           # канал 0 — только для музыки
            music = synth_music()
            if music:
                self.music_ch = pygame.mixer.Channel(0)
                self.music_ch.set_volume(MUSIC_VOLUME)
                self.music_ch.play(music, loops=-1)
        except pygame.error:
            self.music_ch = None
        # ↳ [#анимации] картинка свечения светлячков (2 строки)
        self.glow = pygame.Surface((18, 18), pygame.SRCALPHA)       # свечение светлячков
        pygame.draw.circle(self.glow, (214, 246, 130, 70), (9, 9), 9)
        pygame.draw.circle(self.glow, (214, 246, 130, 120), (9, 9), 5)
        self.cache = {}                                             # готовые миры уровней
        self.best = [0] * len(LEVELS)                               # рекорды за сессию
        self.level_idx = 0
        self.load_level(0)
        self.new_game()
        self.to_menu()

    def new_game(self):
        self.player = Player(80, self.lv["level_len"])
        self.coins = build_coins(self.ground, self.logs, self.lv)
        self.bugs = [Bug(*b, self.lv["bug_speed"]) for b in self.lv["bugs"]]
        self.lives = 3
        self.score = 0
        self.got = 0
        self.check_x = 80
        self.state = "play"
        self.t = 0
        self.play_frames = 0
        self.respawn_wait = 0
        self.particles = []
        self.cam = 0.0
        self.step_timer = 0
        self.menu_sel = 0
        self.rune_prog = []        # какие руны уже горят, по порядку
        self.rune_cd = 0           # пауза после касания, чтобы не звенело каждый кадр
        self.crystal_got = [False] * len(self.lv.get("crystals", []))   # собранные кристаллы
        self.gate_open = 0.0       # 0 — закрыты, 1 — открыты
        self.msg, self.msg_t = "", 0

    def quit(self):
        pygame.quit()
        sys.exit()

    def die(self, water):
        if self.respawn_wait:
            return
        self.lives -= 1
        p = self.player
        if water:
            self.play("splash")
            self.burst(p.x + PW / 2, GROUND_Y + 14, [clr.WATER_LIGHT, clr.WATER, (255, 255, 255)], 18, 8)
        else:
            self.burst(p.x + PW / 2, p.y + PH / 2, [clr.HAT, clr.COIN_C, (255, 255, 255)], 16, 6)
        self.respawn_wait = 70

    def update(self):
        if self.state == "menu":        # в главном меню только крутится фон
            self.t += 1
            return
        if self.state == "paused":      # на паузе замирает всё: игрок, жуки, вода
            return
        self.t += 1
        for q in self.particles:
            q[0] += q[2]
            q[1] += q[3]
            q[3] += 0.35
            q[4] -= 1
        self.particles = [q for q in self.particles if q[4] > 0]
        for b in self.bugs:
            b.update()
        self.bugs = [b for b in self.bugs if b.dead < 30]
        if self.state != "play":
            return
        if self.respawn_wait:
            self.respawn_wait -= 1
            if self.respawn_wait == 0:
                if self.lives <= 0:
                    self.state = "lose"
                else:
                    self.player.reset(self.check_x)
            return
        keys = pygame.key.get_pressed()
        held = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        self.play_frames += 1
        p = self.player
        p.update(keys, held, self.solid_ground(), self.logs)
        # звуки: прыжок и шаги (шаг раз в 13 кадров, пока бежим по земле)
        if p.jumped:
            self.play("jump")
            p.jumped = False
        if p.on_ground and abs(p.vx) > 1.0:
            self.step_timer -= 1
            if self.step_timer <= 0:
                self.play("step")
                self.step_timer = 13
        else:
            self.step_timer = 0
        # контрольная точка — начало последнего берега, где стояли
        if p.ground_seg is not None:
            cp = 80 if p.ground_seg.left == 0 else p.ground_seg.left + 60
            self.check_x = max(self.check_x, cp)
        if p.y + PH > GROUND_Y + 36:
            self.die(water=True)
            return
        pr = p.rect
        for b in self.bugs:
            if b.dead or not pr.colliderect(b.rect):
                continue
            prev_bottom = p.y + PH - p.vy
            if p.vy > 0 and prev_bottom <= b.y + 12:
                b.dead = 1
                p.vy = -9.0
                self.score += 100
                self.burst(b.x + b.w / 2, b.y, [clr.BUG_C, clr.COIN_C], 8, 4)
            else:
                self.die(water=False)
                return
        for c in self.coins:
            if not c[2] and abs(pr.centerx - c[0]) < 20 and abs(pr.centery - c[1]) < 28:
                c[2] = True
                self.got += 1
                self.score += 10
        self.update_puzzle(pr)
        if pr.right >= self.lv["flag_x"]:
            self.state = "win"
            self.score += max(0, 3000 - self.play_frames // 6) + self.lives * 200
            self.best[self.level_idx] = max(self.best[self.level_idx], self.score)

    @staticmethod
    def is_key(e, key, scan_name):
        """Клавиша по символу или по физическому положению: работает и на русской раскладке."""
        return e.key == key or getattr(e, "scancode", None) == getattr(pygame, scan_name, -1)

    def draw(self):
        if self.state == "menu":
            self.draw_title_screen()
            return
        target = self.player.x + PW / 2 - W * 0.4
        target = max(0, min(self.lv["level_len"] - W, target))
        self.cam += (target - self.cam) * 0.12
        self.draw_background()
        self.draw_rivers_back()
        self.draw_ground()
        self.draw_puzzle()
        self.draw_logs()
        self.draw_flag()
        self.draw_coins()
        self.draw_bugs()
        if not self.respawn_wait:
            self.draw_player()
        self.draw_rivers_front()
        for x, y, _, _, life, color in self.particles:
            pygame.draw.circle(self.screen, color, (int(x - self.cam), int(y)), max(2, life // 10))
        self.draw_hud()
        if self.state == "win":
            secs = self.play_frames // FPS
            last = self.level_idx + 1 >= len(LEVELS)
            self.draw_overlay("Лес пройден!" if last else "Ты у флага!", f"Монет: {self.got} из {len(self.coins)}   Время: {secs // 60}:{secs % 60:02d}   Очки: {self.score}")
        elif self.state == "lose":
            self.draw_overlay("Река победила", f"Монет: {self.got}   Очки: {self.score}")
        elif self.state == "paused":
            self.draw_overlay("Пауза", "E — продолжить")

    def run(self):
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.quit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        if self.state == "menu":
                            self.quit()
                        else:
                            self.to_menu()
                        continue
                    if self.state != "menu" and self.is_key(e, pygame.K_r, "KSCAN_R"):
                        self.new_game()
                        continue
                    if self.is_key(e, pygame.K_m, "KSCAN_M"):
                        self.music_on = not self.music_on
                        continue
                    if self.is_key(e, pygame.K_e, "KSCAN_E"):
                        if self.state == "play":          # E: пауза / продолжить
                            self.state = "paused"
                            self.menu_sel = 0
                        elif self.state == "paused":
                            self.state = "play"
                        continue
                    if self.state == "play" and e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                        self.player.buffer = BUFFER
                if self.state != "play":                   # пауза, победа, поражение: работает меню
                    self.menu_event(e)
            self.update()
            self.sync_music()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
