import pygame
import math
from settings import BULLET_SPEED, BULLET_RADIUS, WEAPON_RANGE, LIGHT_BLUE


class Bullet:
    def __init__(self, x, y, target_x, target_y, damage, speed=None, radius=None):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.damage = damage
        self.radius = radius or BULLET_RADIUS
        self.speed = speed or BULLET_SPEED
        self.max_range = WEAPON_RANGE
        self.alive = True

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
        self.x += self.vx * dt
        self.y += self.vy * dt

        traveled = math.sqrt(
            (self.x - self.start_x) ** 2 + (self.y - self.start_y) ** 2
        )
        if traveled >= self.max_range:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        pygame.draw.circle(surface, LIGHT_BLUE, (screen_x, screen_y), self.radius)
        pygame.draw.circle(surface, (200, 230, 255), (screen_x, screen_y), max(1, self.radius - 2))
