import pygame
import math
import random
from settings import ENEMY_TYPES, SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, RED


class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        config = ENEMY_TYPES[enemy_type]
        self.enemy_type = enemy_type
        self.max_hp = config["hp"]
        self.hp = config["hp"]
        self.damage = config["damage"]
        self.speed = config["speed"]
        self.radius = config["radius"]
        self.exp_value = config["exp"]
        self.color = config["color"]
        self.alive = True
        self.is_boss = enemy_type.startswith("boss_")
        self.is_elite = enemy_type.startswith("elite_")
        self.hit_flash_timer = 0

    def update(self, dt, player):
        if not self.alive:
            return
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed * dt
            self.y += (dy / dist) * self.speed * dt

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

    def take_damage(self, damage):
        self.hp -= damage
        self.hit_flash_timer = 0.1
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
            return True
        return False

    def check_collision_with_player(self, player):
        dx = self.x - player.x
        dy = self.y - player.y
        dist = math.sqrt(dx * dx + dy * dy)
        return dist < (self.radius + player.radius)

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)

        # 屏幕外不绘制
        if (screen_x < -50 or screen_x > SCREEN_WIDTH + 50 or
                screen_y < -50 or screen_y > SCREEN_HEIGHT + 50):
            return

        color = WHITE if self.hit_flash_timer > 0 else self.color

        pygame.draw.circle(surface, color, (screen_x, screen_y), self.radius)

        # 精英/Boss外圈
        if self.is_boss:
            pygame.draw.circle(surface, RED, (screen_x, screen_y), self.radius + 3, 2)
            pygame.draw.circle(surface, (255, 200, 0), (screen_x, screen_y), self.radius + 5, 1)
        elif self.is_elite:
            pygame.draw.circle(surface, (255, 165, 0), (screen_x, screen_y), self.radius + 2, 2)

        # 血条
        if self.hp < self.max_hp:
            bar_width = self.radius * 2
            bar_height = 3
            bar_x = screen_x - bar_width // 2
            bar_y = screen_y - self.radius - 8
            hp_ratio = self.hp / self.max_hp
            pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(surface, RED, (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))


def spawn_enemy(player_x, player_y, enemy_type):
    """在玩家视野外生成敌人"""
    angle = random.uniform(0, 2 * math.pi)
    distance = random.uniform(400, 600)
    x = player_x + math.cos(angle) * distance
    y = player_y + math.sin(angle) * distance
    return Enemy(x, y, enemy_type)
