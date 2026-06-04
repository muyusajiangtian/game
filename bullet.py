import pygame
import math
import random
from settings import LIGHT_BLUE, PURPLE, ORANGE, RED, CYAN, YELLOW, GREEN, SCREEN_WIDTH, SCREEN_HEIGHT


class Bullet:
    def __init__(self, x, y, target_x, target_y, damage, speed=600, radius=5,
                 color=None, max_range=500, pierce=False):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.damage = damage
        self.radius = radius
        self.speed = speed
        self.max_range = max_range
        self.alive = True
        self.color = color or LIGHT_BLUE
        self.pierce = pierce
        self.hit_enemies = set()
        self.trail = []
        self.dungeon = None

        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.vx = (dx / dist) * self.speed
            self.vy = (dy / dist) * self.speed
        else:
            self.vx = 0
            self.vy = self.speed

    def update(self, dt):
        # 记录轨迹
        self.trail.append((self.x, self.y))
        if len(self.trail) > 5:
            self.trail.pop(0)

        self.x += self.vx * dt
        self.y += self.vy * dt

        if self.dungeon and self.dungeon.is_solid(self.x, self.y):
            self.alive = False
            return

        traveled = math.sqrt(
            (self.x - self.start_x) ** 2 + (self.y - self.start_y) ** 2
        )
        if traveled >= self.max_range:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        if (screen_x < -50 or screen_x > SCREEN_WIDTH + 50 or
                screen_y < -50 or screen_y > SCREEN_HEIGHT + 50):
            return

        # 尾迹
        for i, (tx, ty) in enumerate(self.trail):
            tsx = int(tx - camera_x)
            tsy = int(ty - camera_y)
            alpha = (i + 1) / len(self.trail)
            r = max(1, int(self.radius * alpha * 0.6))
            trail_color = tuple(max(0, int(c * alpha * 0.5)) for c in self.color)
            pygame.draw.circle(surface, trail_color, (tsx, tsy), r)

        # 子弹本体
        pygame.draw.circle(surface, self.color, (screen_x, screen_y), self.radius)
        inner_color = tuple(min(255, c + 60) for c in self.color)
        pygame.draw.circle(surface, inner_color, (screen_x, screen_y), max(1, self.radius - 2))


class MeleeSlash:
    """战士近战斩击效果"""
    def __init__(self, x, y, direction_x, direction_y, damage, radius=60):
        self.x = x
        self.y = y
        self.damage = damage
        self.radius = radius
        self.alive = True
        self.lifetime = 0.25
        self.timer = 0
        self.direction_x = direction_x
        self.direction_y = direction_y
        self.hit_enemies = set()
        self.angle = math.atan2(direction_y, direction_x)
        self.dungeon = None

        dist = math.sqrt(direction_x ** 2 + direction_y ** 2)
        if dist > 0:
            self.x = x + (direction_x / dist) * 40
            self.y = y + (direction_y / dist) * 40

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.lifetime:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        progress = self.timer / self.lifetime
        alpha = 1.0 - progress

        # 弧线半径与伤害判定半径一致
        r = self.radius
        color = (255, int(120 * alpha), int(30 * alpha))
        sweep_angle = math.pi * 0.8
        start_angle = self.angle - sweep_angle / 2 + progress * math.pi * 0.5
        end_angle = start_angle + sweep_angle

        rect = pygame.Rect(screen_x - r, screen_y - r, r * 2, r * 2)
        if r > 5:
            pygame.draw.arc(surface, color, rect, -end_angle, -start_angle, 4)
            inner_r = int(r * 0.6)
            inner_rect = pygame.Rect(screen_x - inner_r, screen_y - inner_r, inner_r * 2, inner_r * 2)
            inner_color = (255, int(200 * alpha), int(100 * alpha))
            pygame.draw.arc(surface, inner_color, inner_rect, -end_angle, -start_angle, 2)

        # 切割线特效
        for i in range(3):
            a = self.angle + random.uniform(-0.5, 0.5)
            dist = random.uniform(20, r * 0.8)
            px = screen_x + int(math.cos(a) * dist)
            py = screen_y + int(math.sin(a) * dist)
            if alpha > 0.3:
                pygame.draw.circle(surface, (255, 200, 50), (px, py), int(2 * alpha))


class MagicOrb:
    """法师魔法弹，带有小范围爆炸"""
    def __init__(self, x, y, target_x, target_y, damage, speed=400, max_range=300):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.damage = damage
        self.speed = speed
        self.max_range = max_range
        self.radius = 8
        self.explosion_radius = 55
        self.alive = True
        self.exploding = False
        self.explosion_timer = 0
        self.explosion_duration = 0.35
        self.hit_enemies = set()
        self.trail = []
        self.orbit_angle = 0
        self.dungeon = None

        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.vx = (dx / dist) * self.speed
            self.vy = (dy / dist) * self.speed
        else:
            self.vx = 0
            self.vy = self.speed

    def update(self, dt):
        if self.exploding:
            self.explosion_timer += dt
            if self.explosion_timer >= self.explosion_duration:
                self.alive = False
            return

        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)

        self.orbit_angle += dt * 10
        self.x += self.vx * dt
        self.y += self.vy * dt

        if self.dungeon and self.dungeon.is_solid(self.x, self.y):
            self.explode()
            return

        traveled = math.sqrt(
            (self.x - self.start_x) ** 2 + (self.y - self.start_y) ** 2
        )
        if traveled >= self.max_range:
            self.alive = False

    def explode(self):
        self.exploding = True
        self.explosion_timer = 0

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        if self.exploding:
            progress = self.explosion_timer / self.explosion_duration
            r = int(self.explosion_radius * (0.3 + 0.7 * progress))
            alpha = 1.0 - progress

            # 多层爆炸环
            outer_color = (160 + int(60 * progress), int(50 * alpha), int(200 * alpha))
            pygame.draw.circle(surface, outer_color, (screen_x, screen_y), r, 3)
            if r > 10:
                inner_color = (200, int(100 * alpha), 255)
                pygame.draw.circle(surface, inner_color, (screen_x, screen_y), int(r * 0.6))
            if r > 5:
                core_color = (255, int(200 * alpha), 255)
                pygame.draw.circle(surface, core_color, (screen_x, screen_y), int(r * 0.3))

            # 爆炸粒子
            for i in range(4):
                angle = progress * math.pi * 4 + i * math.pi / 2
                px = screen_x + int(math.cos(angle) * r * 0.7)
                py = screen_y + int(math.sin(angle) * r * 0.7)
                pygame.draw.circle(surface, (200, 100, 255), (px, py), max(1, int(3 * alpha)))
        else:
            # 尾迹
            for i, (tx, ty) in enumerate(self.trail):
                tsx = int(tx - camera_x)
                tsy = int(ty - camera_y)
                alpha = (i + 1) / len(self.trail)
                r = max(1, int(self.radius * alpha * 0.5))
                pygame.draw.circle(surface, (100, 30, int(150 * alpha)), (tsx, tsy), r)

            # 主体
            pygame.draw.circle(surface, PURPLE, (screen_x, screen_y), self.radius)
            pygame.draw.circle(surface, (200, 100, 255), (screen_x, screen_y), self.radius - 3)

            # 环绕粒子
            for i in range(3):
                angle = self.orbit_angle + i * (math.pi * 2 / 3)
                ox = screen_x + int(math.cos(angle) * (self.radius + 3))
                oy = screen_y + int(math.sin(angle) * (self.radius + 3))
                pygame.draw.circle(surface, CYAN, (ox, oy), 2)
