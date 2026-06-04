import pygame
import math
import random


class Particle:
    """单个粒子"""
    def __init__(self, x, y, vx, vy, color, size, lifetime, gravity=0, fade=True, shrink=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.max_size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.gravity = gravity
        self.fade = fade
        self.shrink = shrink
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.vx *= 0.98
        self.vy *= 0.98
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        if not self.alive:
            return
        sx = int(self.x - camera_x)
        sy = int(self.y - camera_y)
        if sx < -20 or sx > surface.get_width() + 20 or sy < -20 or sy > surface.get_height() + 20:
            return

        progress = 1.0 - (self.lifetime / self.max_lifetime)
        size = self.size
        if self.shrink:
            size = max(1, int(self.size * (1.0 - progress)))

        alpha = 1.0
        if self.fade:
            alpha = 1.0 - progress

        r = min(255, int(self.color[0] * alpha))
        g = min(255, int(self.color[1] * alpha))
        b = min(255, int(self.color[2] * alpha))

        if size > 1:
            pygame.draw.circle(surface, (r, g, b), (sx, sy), size)
        else:
            surface.set_at((sx, sy), (r, g, b))


class DamageNumber:
    """伤害数字飘字"""
    def __init__(self, x, y, damage, color=(255, 255, 255), is_crit=False):
        self.x = x
        self.y = y
        self.damage = damage
        self.color = color
        self.is_crit = is_crit
        self.lifetime = 0.8
        self.max_lifetime = 0.8
        self.alive = True
        self.vy = -80
        self.vx = random.uniform(-20, 20)
        self.font_size = 18 if not is_crit else 26

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 60 * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surface, camera_x, camera_y, font, font_crit):
        if not self.alive:
            return
        sx = int(self.x - camera_x)
        sy = int(self.y - camera_y)
        progress = 1.0 - (self.lifetime / self.max_lifetime)
        alpha = max(0, 1.0 - progress * 1.2)

        r = min(255, int(self.color[0] * alpha))
        g = min(255, int(self.color[1] * alpha))
        b = min(255, int(self.color[2] * alpha))

        text = str(int(self.damage))
        if self.is_crit:
            text = f"暴击!{text}"
            rendered = font_crit.render(text, True, (r, g, b))
        else:
            rendered = font.render(text, True, (r, g, b))

        rect = rendered.get_rect(center=(sx, sy))
        surface.blit(rendered, rect)


class ParticleSystem:
    """全局粒子系统"""
    def __init__(self):
        self.particles = []
        self.damage_numbers = []
        self._init_fonts()

    def _init_fonts(self):
        font_name = "C:/Windows/Fonts/msyh.ttc"
        try:
            self.font_damage = pygame.font.Font(font_name, 16)
            self.font_crit = pygame.font.Font(font_name, 22)
        except FileNotFoundError:
            self.font_damage = pygame.font.Font(None, 16)
            self.font_crit = pygame.font.Font(None, 22)

    def emit_death_burst(self, x, y, color, count=12):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(80, 200)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            size = random.randint(2, 5)
            lifetime = random.uniform(0.3, 0.7)
            r = min(255, color[0] + random.randint(-30, 30))
            g = min(255, color[1] + random.randint(-30, 30))
            b = min(255, color[2] + random.randint(-30, 30))
            r = max(0, r)
            g = max(0, g)
            b = max(0, b)
            self.particles.append(Particle(x, y, vx, vy, (r, g, b), size, lifetime, gravity=100))

    def emit_hit_spark(self, x, y, color=(255, 200, 50), count=5):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 150)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            size = random.randint(1, 3)
            lifetime = random.uniform(0.1, 0.3)
            self.particles.append(Particle(x, y, vx, vy, color, size, lifetime))

    def emit_level_up(self, x, y, count=30):
        colors = [(255, 215, 0), (255, 255, 100), (200, 255, 50)]
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(100, 300)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 50
            size = random.randint(2, 5)
            lifetime = random.uniform(0.5, 1.2)
            color = random.choice(colors)
            self.particles.append(Particle(x, y, vx, vy, color, size, lifetime, gravity=-50))

    def emit_heal(self, x, y, count=8):
        for _ in range(count):
            vx = random.uniform(-30, 30)
            vy = random.uniform(-80, -40)
            size = random.randint(2, 4)
            lifetime = random.uniform(0.4, 0.8)
            color = (50, 255, 50)
            self.particles.append(Particle(x, y, vx, vy, color, size, lifetime, gravity=-20))

    def emit_trail(self, x, y, color, count=2):
        for _ in range(count):
            vx = random.uniform(-10, 10)
            vy = random.uniform(-10, 10)
            size = random.randint(1, 2)
            lifetime = random.uniform(0.1, 0.25)
            self.particles.append(Particle(x, y, vx, vy, color, size, lifetime))

    def emit_ultimate_ready(self, x, y):
        colors = [(0, 220, 220), (100, 255, 255), (255, 255, 200)]
        for _ in range(5):
            angle = random.uniform(0, 2 * math.pi)
            dist = random.uniform(15, 30)
            px = x + math.cos(angle) * dist
            py = y + math.sin(angle) * dist
            vy = random.uniform(-40, -20)
            size = random.randint(1, 3)
            lifetime = random.uniform(0.3, 0.6)
            color = random.choice(colors)
            self.particles.append(Particle(px, py, 0, vy, color, size, lifetime))

    def emit_coin_pickup(self, x, y):
        for _ in range(3):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(20, 50)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 20
            size = 1
            lifetime = random.uniform(0.15, 0.3)
            self.particles.append(Particle(x, y, vx, vy, (255, 210, 50), size, lifetime))

    def add_damage_number(self, x, y, damage, color=(255, 255, 255), is_crit=False):
        self.damage_numbers.append(DamageNumber(x, y, damage, color, is_crit))

    def update(self, dt):
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

        for d in self.damage_numbers:
            d.update(dt)
        self.damage_numbers = [d for d in self.damage_numbers if d.alive]

    def draw(self, surface, camera_x, camera_y):
        for p in self.particles:
            p.draw(surface, camera_x, camera_y)
        for d in self.damage_numbers:
            d.draw(surface, camera_x, camera_y, self.font_damage, self.font_crit)
