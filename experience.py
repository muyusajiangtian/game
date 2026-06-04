import pygame
import math
import random
from settings import EXP_RADIUS, EXP_FLY_SPEED, YELLOW, GREEN, GOLD


class ExpOrb:
    def __init__(self, x, y, value):
        self.x = x
        self.y = y
        self.value = value
        self.radius = 4
        self.alive = True
        self.attracted = False
        self.pulse_timer = random.uniform(0, math.pi * 2)
        self.float_offset = random.uniform(0, math.pi * 2)

    def update(self, dt, player):
        if not self.alive:
            return 0

        self.pulse_timer += dt * 3
        self.float_offset += dt * 2

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        attract_range = player.get_attract_range()
        if dist < attract_range:
            self.attracted = True

        if self.attracted:
            if dist > 0:
                speed = EXP_FLY_SPEED * (1 + (attract_range - dist) / attract_range)
                self.x += (dx / dist) * speed * dt
                self.y += (dy / dist) * speed * dt

            if dist < player.radius + self.radius:
                self.alive = False
                return self.value
        return 0

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y + math.sin(self.float_offset) * 3)
        alpha = 0.6 + math.sin(self.pulse_timer) * 0.3
        r = max(2, int(3 * (0.8 + math.sin(self.pulse_timer) * 0.2)))
        color = (int(100 * alpha), int(220 * alpha), int(150 * alpha))
        pygame.draw.circle(surface, color, (screen_x, screen_y), r)
        if r >= 2:
            inner_color = (int(150 * alpha), int(255 * alpha), int(200 * alpha))
            pygame.draw.circle(surface, inner_color, (screen_x, screen_y), max(1, r - 1))


class Coin:
    """击杀掉落金币"""
    def __init__(self, x, y, value=1):
        self.x = x
        self.y = y
        self.value = value
        self.radius = 4
        self.alive = True
        self.attracted = False
        self.vy = random.uniform(-50, -25)
        self.vx = random.uniform(-20, 20)
        self.spawn_timer = 0.25

    def update(self, dt, player):
        if not self.alive:
            return 0

        if self.spawn_timer > 0:
            self.spawn_timer -= dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.vy += 180 * dt
            return 0

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        attract_range = player.get_attract_range() * 0.7
        if dist < attract_range:
            self.attracted = True

        if self.attracted:
            if dist > 0:
                speed = 350
                self.x += (dx / dist) * speed * dt
                self.y += (dy / dist) * speed * dt

            if dist < player.radius + self.radius:
                self.alive = False
                return self.value
        return 0

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        pygame.draw.circle(surface, (200, 170, 0), (screen_x, screen_y), 4)
        pygame.draw.circle(surface, (255, 220, 50), (screen_x, screen_y), 3)
        pygame.draw.circle(surface, (255, 240, 130), (screen_x, screen_y), 1)
