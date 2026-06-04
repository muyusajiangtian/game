import math
import random
import pygame
from bullet import Bullet, MeleeSlash, MagicOrb
from settings import CHARACTER_CONFIGS, RED, PURPLE, GREEN, CYAN, YELLOW, ORANGE, GOLD


class Weapon:
    def __init__(self, player):
        self.player = player
        self.cooldown = 0.0
        self.character_type = player.character_type

    @property
    def fire_interval(self):
        return 1.0 / self.player.get_attack_rate()

    def update(self, dt, player, enemies, bullets):
        if self.cooldown > 0:
            self.cooldown -= dt
            return

        target = self._find_nearest_enemy(player, enemies)
        if target is None:
            return

        self.cooldown = self.fire_interval
        self._attack(player, target, bullets)

    def _attack(self, player, target, bullets):
        if self.character_type == "warrior":
            dx = target.x - player.x
            dy = target.y - player.y
            slash = MeleeSlash(player.x, player.y, dx, dy,
                               player.get_attack_damage(), radius=65)
            bullets.append(slash)
        elif self.character_type == "mage":
            orb = MagicOrb(player.x, player.y, target.x, target.y,
                           player.get_attack_damage(),
                           speed=420, max_range=player.get_attack_range())
            bullets.append(orb)
        elif self.character_type == "archer":
            bullet = Bullet(player.x, player.y, target.x, target.y,
                            player.get_attack_damage(),
                            speed=900, radius=4, color=GREEN,
                            max_range=player.get_attack_range())
            bullets.append(bullet)

    def _find_nearest_enemy(self, player, enemies):
        nearest = None
        min_dist = player.get_attack_range()
        for enemy in enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < min_dist:
                min_dist = dist
                nearest = enemy
        return nearest


class UltimateSystem:
    """大招系统"""

    def __init__(self):
        self.effects = []
        self.exp_orbs = None

    def activate(self, player, enemies, bullets, exp_orbs, on_kill_callback=None):
        if not player.use_ultimate():
            return False

        self.exp_orbs = exp_orbs
        self.on_kill_callback = on_kill_callback

        if player.character_type == "warrior":
            self._warrior_ultimate(player, enemies)
        elif player.character_type == "mage":
            self._mage_ultimate(player, enemies, bullets)
        elif player.character_type == "archer":
            self._archer_ultimate(player, bullets)

        return True

    def _warrior_ultimate(self, player, enemies):
        config = CHARACTER_CONFIGS["warrior"]
        damage = config["ultimate_damage"] + player.damage_bonus * 2
        ult_range = config["ultimate_range"]

        for enemy in enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < ult_range:
                killed = enemy.take_damage(damage)
                if killed and self.on_kill_callback:
                    self.on_kill_callback(enemy)
                if dist > 0:
                    force = 600
                    enemy.x += (dx / dist) * force * 0.3
                    enemy.y += (dy / dist) * force * 0.3

        self.effects.append(WhirlwindEffect(player.x, player.y, ult_range))

    def _mage_ultimate(self, player, enemies, bullets):
        config = CHARACTER_CONFIGS["mage"]
        damage = config["ultimate_damage"] + player.damage_bonus * 2
        ult_range = config["ultimate_range"]

        targets = []
        for enemy in enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < ult_range:
                targets.append(enemy)

        meteor_positions = []
        if targets:
            for i in range(min(10, max(4, len(targets)))):
                t = random.choice(targets)
                mx = t.x + random.uniform(-50, 50)
                my = t.y + random.uniform(-50, 50)
                meteor_positions.append((mx, my))
        else:
            for i in range(6):
                angle = random.uniform(0, 2 * math.pi)
                dist = random.uniform(50, 200)
                mx = player.x + math.cos(angle) * dist
                my = player.y + math.sin(angle) * dist
                meteor_positions.append((mx, my))

        for mx, my in meteor_positions:
            self.effects.append(MeteorEffect(mx, my, 75, damage, enemies, player, self.on_kill_callback))

    def _archer_ultimate(self, player, bullets):
        config = CHARACTER_CONFIGS["archer"]
        damage = config["ultimate_damage"] + player.damage_bonus
        ult_range = config["ultimate_range"]

        mouse_x, mouse_y = pygame.mouse.get_pos()
        from settings import SCREEN_WIDTH, SCREEN_HEIGHT
        world_target_x = player.x + (mouse_x - SCREEN_WIDTH // 2)
        world_target_y = player.y + (mouse_y - SCREEN_HEIGHT // 2)

        base_dx = world_target_x - player.x
        base_dy = world_target_y - player.y
        base_dist = math.sqrt(base_dx ** 2 + base_dy ** 2)
        if base_dist == 0:
            base_dx, base_dy = 1, 0
            base_dist = 1

        base_angle = math.atan2(base_dy, base_dx)
        num_arrows = 25
        spread = math.radians(45)

        for i in range(num_arrows):
            angle = base_angle + random.uniform(-spread, spread)
            tx = player.x + math.cos(angle) * ult_range
            ty = player.y + math.sin(angle) * ult_range
            arrow = Bullet(player.x, player.y, tx, ty, damage,
                           speed=1100, radius=3, color=YELLOW,
                           max_range=ult_range, pierce=True)
            bullets.append(arrow)

        self.effects.append(ArrowRainEffect(player.x, player.y, base_angle, spread, ult_range))

    def update(self, dt):
        alive_effects = []
        for effect in self.effects:
            effect.update(dt)
            if effect.alive:
                alive_effects.append(effect)
        self.effects = alive_effects

    def draw(self, surface, camera_x, camera_y):
        for effect in self.effects:
            effect.draw(surface, camera_x, camera_y)


class WhirlwindEffect:
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.alive = True
        self.timer = 0
        self.duration = 0.6

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.duration:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        progress = self.timer / self.duration
        alpha = 1.0 - progress

        # 多层旋转环
        for layer in range(4):
            r = int(self.radius * (0.2 + 0.8 * progress) * (1.0 - layer * 0.15))
            angle_offset = progress * 900 + layer * 90
            color = (
                int(255 * alpha),
                int((80 + layer * 40) * alpha),
                int(30 * alpha)
            )
            if r > 5:
                pygame.draw.circle(surface, color, (screen_x, screen_y), r, 2)

        # 旋风线条
        num_lines = 8
        for i in range(num_lines):
            angle = math.radians(progress * 900 + i * (360 / num_lines))
            inner_r = int(self.radius * 0.2 * (1 - progress))
            outer_r = int(self.radius * (0.3 + 0.7 * progress))
            ix = screen_x + int(math.cos(angle) * inner_r)
            iy = screen_y + int(math.sin(angle) * inner_r)
            ox = screen_x + int(math.cos(angle + 0.5) * outer_r)
            oy = screen_y + int(math.sin(angle + 0.5) * outer_r)
            line_color = (int(255 * alpha), int(200 * alpha), int(50 * alpha))
            pygame.draw.line(surface, line_color, (ix, iy), (ox, oy), 2)


class MeteorEffect:
    def __init__(self, x, y, radius, damage, enemies, player, on_kill_callback):
        self.x = x
        self.y = y
        self.radius = radius
        self.damage = damage
        self.alive = True
        self.timer = 0
        self.duration = 0.7
        self.has_damaged = False
        self.enemies = enemies
        self.player = player
        self.on_kill_callback = on_kill_callback

    def update(self, dt):
        self.timer += dt
        if self.timer >= 0.25 and not self.has_damaged:
            self.has_damaged = True
            for enemy in self.enemies:
                if not enemy.alive:
                    continue
                dx = enemy.x - self.x
                dy = enemy.y - self.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < self.radius:
                    killed = enemy.take_damage(self.damage)
                    if killed and self.on_kill_callback:
                        self.on_kill_callback(enemy)
        if self.timer >= self.duration:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        progress = self.timer / self.duration

        if progress < 0.35:
            # 预警阶段 - 收缩圈 + 从天而降的线
            warn_progress = progress / 0.35
            r = int(self.radius * (1.8 - 0.8 * warn_progress))
            pygame.draw.circle(surface, (255, 80, 0), (screen_x, screen_y), r, 1)
            # 陨石下落线
            fall_y = screen_y - int(100 * (1.0 - warn_progress))
            pygame.draw.circle(surface, (255, 150, 0), (screen_x, fall_y), 6)
            pygame.draw.line(surface, (255, 100, 0), (screen_x, fall_y), (screen_x, screen_y), 1)
        else:
            # 爆炸阶段
            exp_progress = (progress - 0.35) / 0.65
            r = int(self.radius * (0.4 + 0.6 * exp_progress))
            alpha = 1.0 - exp_progress

            # 外层爆炸
            outer_color = (int(255 * alpha), int(100 * alpha), 0)
            pygame.draw.circle(surface, outer_color, (screen_x, screen_y), r)
            # 内层亮核
            inner_r = int(r * 0.5 * (1 - exp_progress))
            if inner_r > 2:
                pygame.draw.circle(surface, (255, int(255 * alpha), int(100 * alpha)), (screen_x, screen_y), inner_r)
            # 火花飞溅
            for i in range(6):
                angle = exp_progress * 720 + i * 60
                rad = math.radians(angle)
                spark_r = int(r * 0.8)
                sx = screen_x + int(math.cos(rad) * spark_r)
                sy = screen_y + int(math.sin(rad) * spark_r)
                if alpha > 0.2:
                    pygame.draw.circle(surface, (255, 200, 50), (sx, sy), max(1, int(3 * alpha)))


class ArrowRainEffect:
    """箭雨视觉特效"""
    def __init__(self, x, y, angle, spread, length):
        self.x = x
        self.y = y
        self.angle = angle
        self.spread = spread
        self.length = length
        self.alive = True
        self.timer = 0
        self.duration = 0.4

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.duration:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        progress = self.timer / self.duration
        alpha = 1.0 - progress

        # 扇形指示
        for i in range(12):
            angle = self.angle + random.uniform(-self.spread, self.spread)
            dist = random.uniform(30, self.length * progress)
            px = screen_x + int(math.cos(angle) * dist)
            py = screen_y + int(math.sin(angle) * dist)
            color = (int(255 * alpha), int(220 * alpha), 0)
            pygame.draw.circle(surface, color, (px, py), max(1, int(2 * alpha)))
