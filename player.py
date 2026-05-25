import pygame
import math
from settings import (
    PLAYER_HP, PLAYER_SPEED, PLAYER_RADIUS,
    PLAYER_INVINCIBLE_TIME, PLAYER_KNOCKBACK_FORCE,
    WHITE, RED, YELLOW, EXP_ATTRACT_RANGE
)


class Player:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.radius = PLAYER_RADIUS
        self.max_hp = PLAYER_HP
        self.hp = PLAYER_HP
        self.speed = PLAYER_SPEED
        self.level = 1
        self.exp = 0
        self.exp_to_level = 100
        self.invincible_timer = 0.0
        self.knockback_vx = 0.0
        self.knockback_vy = 0.0
        self.alive = True
        self.move_dx = 0.0
        self.move_dy = 0.0

        # 升级加成
        self.speed_bonus = 0
        self.hp_regen = 0
        self.attract_bonus = 0
        self.armor = 0

    def update(self, dt):
        if not self.alive:
            return

        # 移动（move_dx/dy 由 Game 每帧设置）
        actual_speed = self.speed + self.speed_bonus
        self.x += self.move_dx * actual_speed * dt
        self.y += self.move_dy * actual_speed * dt

        # 击退
        self.x += self.knockback_vx * dt
        self.y += self.knockback_vy * dt
        self.knockback_vx *= 0.85
        self.knockback_vy *= 0.85
        if abs(self.knockback_vx) < 5:
            self.knockback_vx = 0
        if abs(self.knockback_vy) < 5:
            self.knockback_vy = 0

        # 无敌计时
        if self.invincible_timer > 0:
            self.invincible_timer -= dt

        # 生命恢复
        if self.hp_regen > 0:
            self.hp = min(self.max_hp, self.hp + self.hp_regen * dt)

    def set_movement(self, dx, dy):
        """设置归一化的移动方向，由Game每帧调用"""
        self.move_dx = dx
        self.move_dy = dy

    def take_damage(self, damage, source_x, source_y):
        if self.invincible_timer > 0:
            return
        actual_damage = max(1, damage - self.armor)
        self.hp -= actual_damage
        self.invincible_timer = PLAYER_INVINCIBLE_TIME

        dx = self.x - source_x
        dy = self.y - source_y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.knockback_vx = (dx / dist) * PLAYER_KNOCKBACK_FORCE
            self.knockback_vy = (dy / dist) * PLAYER_KNOCKBACK_FORCE

        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_level:
            self.exp -= self.exp_to_level
            self.level += 1
            self.exp_to_level = int(self.exp_to_level * 1.2)
            return True
        return False

    def get_attract_range(self):
        return EXP_ATTRACT_RANGE + self.attract_bonus

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)

        # 无敌闪烁
        if self.invincible_timer > 0 and int(self.invincible_timer * 10) % 2 == 0:
            color = YELLOW
        else:
            color = WHITE

        # 身体
        pygame.draw.circle(surface, color, (screen_x, screen_y), self.radius)
        pygame.draw.circle(surface, (180, 180, 180), (screen_x, screen_y), self.radius, 2)

        # 移动方向指示器
        if self.move_dx != 0 or self.move_dy != 0:
            tip_x = screen_x + int(self.move_dx * (self.radius + 6))
            tip_y = screen_y + int(self.move_dy * (self.radius + 6))
            pygame.draw.circle(surface, YELLOW, (tip_x, tip_y), 3)

        # 血条
        bar_width = 30
        bar_height = 4
        bar_x = screen_x - bar_width // 2
        bar_y = screen_y - self.radius - 10
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, (60, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(surface, (50, 200, 50), (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
