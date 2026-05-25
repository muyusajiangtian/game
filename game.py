import pygame
import math
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from player import Player
from weapon import Weapon
from bullet import Bullet
from enemy import Enemy
from experience import ExpOrb
from wave_manager import WaveManager
from upgrade import UpgradeSystem
from ui import UI


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.running = True
        self.reset()

    def reset(self):
        self.player = Player(0, 0)
        self.weapon = Weapon()
        self.bullets = []
        self.enemies = []
        self.exp_orbs = []
        self.wave_manager = WaveManager()
        self.upgrade_system = UpgradeSystem()
        self.game_over = False

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            if dt > 0.05:
                dt = 0.05

            self._process_events()

            if not self.game_over and not self.upgrade_system.choosing:
                self._update_input()
                self._update(dt)

            self._draw()

        pygame.quit()

    def _process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.reset()
                elif self.upgrade_system.choosing:
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        self.upgrade_system.select(0, self.player, self.weapon)
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        self.upgrade_system.select(1, self.player, self.weapon)
                    elif event.key in (pygame.K_3, pygame.K_KP3):
                        self.upgrade_system.select(2, self.player, self.weapon)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.upgrade_system.choosing and event.button == 1:
                    clicked = self.ui.get_upgrade_click(event.pos, len(self.upgrade_system.choices))
                    if clicked is not None:
                        self.upgrade_system.select(clicked, self.player, self.weapon)

    def _update_input(self):
        """读取键盘状态，计算移动方向传给玩家"""
        keys = pygame.key.get_pressed()
        dx = 0.0
        dy = 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1.0

        # 归一化对角线
        if dx != 0.0 and dy != 0.0:
            dx *= 0.70710678
            dy *= 0.70710678

        self.player.set_movement(dx, dy)

    def _update(self, dt):
        # 玩家移动
        self.player.update(dt)

        if not self.player.alive:
            self.game_over = True
            return

        # 武器射击
        self.weapon.update(dt, self.player, self.enemies, self.bullets)

        # 子弹飞行 + 碰撞
        alive_bullets = []
        for bullet in self.bullets:
            bullet.update(dt)
            if not bullet.alive:
                continue
            hit = False
            for enemy in self.enemies:
                if not enemy.alive:
                    continue
                dx = bullet.x - enemy.x
                dy = bullet.y - enemy.y
                dist_sq = dx * dx + dy * dy
                combined_r = bullet.radius + enemy.radius
                if dist_sq < combined_r * combined_r:
                    killed = enemy.take_damage(bullet.damage)
                    hit = True
                    if killed:
                        self.exp_orbs.append(ExpOrb(enemy.x, enemy.y, enemy.exp_value))
                    break
            if not hit:
                alive_bullets.append(bullet)
        self.bullets = alive_bullets

        # 敌人AI + 碰撞玩家
        self.wave_manager.update(dt, self.player, self.enemies)
        alive_enemies = []
        for enemy in self.enemies:
            enemy.update(dt, self.player)
            if not enemy.alive:
                continue
            if enemy.check_collision_with_player(self.player):
                self.player.take_damage(enemy.damage, enemy.x, enemy.y)
            alive_enemies.append(enemy)
        self.enemies = alive_enemies

        # 经验球
        alive_orbs = []
        for orb in self.exp_orbs:
            gained = orb.update(dt, self.player)
            if orb.alive:
                alive_orbs.append(orb)
            elif gained > 0:
                leveled = self.player.gain_exp(gained)
                if leveled:
                    self.upgrade_system.start_choice()
        self.exp_orbs = alive_orbs

    def _draw(self):
        self.screen.fill((15, 15, 25))

        camera_x = self.player.x - SCREEN_WIDTH // 2
        camera_y = self.player.y - SCREEN_HEIGHT // 2

        self._draw_ground(camera_x, camera_y)

        for orb in self.exp_orbs:
            orb.draw(self.screen, camera_x, camera_y)

        for bullet in self.bullets:
            bullet.draw(self.screen, camera_x, camera_y)

        for enemy in self.enemies:
            enemy.draw(self.screen, camera_x, camera_y)

        self.player.draw(self.screen, camera_x, camera_y)

        self.ui.draw_hud(
            self.screen, self.player, self.weapon,
            self.wave_manager, len(self.bullets)
        )

        if self.upgrade_system.choosing:
            self.ui.draw_upgrade_menu(self.screen, self.upgrade_system.choices)

        if self.game_over:
            self.ui.draw_game_over(self.screen, self.player, self.wave_manager)

        pygame.display.flip()

    def _draw_ground(self, camera_x, camera_y):
        """绘制清晰可见的地面网格+坐标点，确保移动有明显参照"""
        grid_size = 100
        grid_color = (45, 45, 65)
        dot_color = (60, 60, 90)

        # 计算可见区域的网格起始坐标（世界坐标对齐）
        start_wx = int(camera_x // grid_size) * grid_size
        start_wy = int(camera_y // grid_size) * grid_size

        # 画竖线和横线
        x = start_wx
        while x < camera_x + SCREEN_WIDTH + grid_size:
            sx = int(x - camera_x)
            pygame.draw.line(self.screen, grid_color, (sx, 0), (sx, SCREEN_HEIGHT))
            x += grid_size

        y = start_wy
        while y < camera_y + SCREEN_HEIGHT + grid_size:
            sy = int(y - camera_y)
            pygame.draw.line(self.screen, grid_color, (0, sy), (SCREEN_WIDTH, sy))
            y += grid_size

        # 在交叉点画小圆点作为移动参照
        gx = start_wx
        while gx < camera_x + SCREEN_WIDTH + grid_size:
            gy = start_wy
            while gy < camera_y + SCREEN_HEIGHT + grid_size:
                sx = int(gx - camera_x)
                sy = int(gy - camera_y)
                if 0 <= sx < SCREEN_WIDTH and 0 <= sy < SCREEN_HEIGHT:
                    pygame.draw.circle(self.screen, dot_color, (sx, sy), 2)
                gy += grid_size
            gx += grid_size
