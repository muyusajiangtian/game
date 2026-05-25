import pygame
import math
from settings import EXP_RADIUS, EXP_FLY_SPEED, YELLOW, GREEN


class ExpOrb:
    def __init__(self, x, y, value):
        self.x = x
        self.y = y
        self.value = value
        self.radius = EXP_RADIUS
        self.alive = True
        self.attracted = False

    def update(self, dt, player):
        if not self.alive:
            return

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        attract_range = player.get_attract_range()
        if dist < attract_range:
            self.attracted = True

        if self.attracted:
            if dist > 0:
                speed = EXP_FLY_SPEED
                self.x += (dx / dist) * speed * dt
                self.y += (dy / dist) * speed * dt

            # 拾取判定
            if dist < player.radius + self.radius:
                self.alive = False
                return self.value
        return 0

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        pygame.draw.circle(surface, GREEN, (screen_x, screen_y), self.radius)
        pygame.draw.circle(surface, YELLOW, (screen_x, screen_y), self.radius - 2)
