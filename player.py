import pygame
import math
from settings import (
    PLAYER_INVINCIBLE_TIME, PLAYER_KNOCKBACK_FORCE,
    CHARACTER_CONFIGS, EXP_ATTRACT_RANGE,
    WHITE, RED, YELLOW, CYAN, GOLD, BLACK
)


class Player:
    def __init__(self, x, y, character_type, difficulty_config):
        config = CHARACTER_CONFIGS[character_type]
        self.character_type = character_type
        self.difficulty_config = difficulty_config
        self.dungeon = None
        self.x = float(x)
        self.y = float(y)
        self.radius = config["radius"]
        self.max_hp = config["hp"]
        self.hp = config["hp"]
        self.speed = config["speed"]
        self.color = config["color"]
        self.level = 1
        self.exp = 0
        self.exp_to_level = 80
        self.invincible_timer = 0.0
        self.knockback_vx = 0.0
        self.knockback_vy = 0.0
        self.alive = True
        self.move_dx = 0.0
        self.move_dy = 0.0
        self.kills = 0
        self.coins = 0
        self.total_coins = 0

        # 升级加成
        self.speed_bonus = 0
        self.hp_regen = 0
        self.attract_bonus = 0
        self.armor = 0
        self.damage_bonus = 0
        self.attack_rate_bonus = 0.0
        self.range_bonus = 0
        self.crit_chance = 0.0
        self.lifesteal = 0.0
        self.crit_damage = 2.0
        self.damage_taken_mult = 1.0

        # 大招系统
        self.ultimate_cooldown_max = config["ultimate_cooldown"]
        self.ultimate_cooldown = 0.0
        self.ultimate_ready = True
        self.ultimate_charge = config["ultimate_cooldown"]
        self.ultimate_regen_rate = config["ultimate_cooldown"] / 60.0

        # 主动技能
        self.skill_cooldown_max = config["skill_cooldown"]
        self.skill_cooldown = 0.0
        self.skill_ready = True

        # 被动效果
        self.passives = []
        self.applied_upgrades = []
        self.purchased_items = []

        # Buff 系统
        self.buff_attack_rate = 0.0
        self.buff_attack_rate_timer = 0.0
        self.buff_invincible_timer = 0.0

        # 动画
        self.anim_timer = 0.0
        self.facing_angle = 0.0
        self.walk_cycle = 0.0
        self.dash_trail = []

    def update(self, dt):
        if not self.alive:
            return

        self.anim_timer += dt
        actual_speed = self.speed + self.speed_bonus

        # 走路动画周期
        if self.move_dx != 0 or self.move_dy != 0:
            self.walk_cycle += dt * 8
            self.facing_angle = math.atan2(self.move_dy, self.move_dx)
            # 残影
            if len(self.dash_trail) < 5:
                self.dash_trail.append((self.x, self.y, 0.15))

        self.x += self.move_dx * actual_speed * dt
        self.y += self.move_dy * actual_speed * dt

        self.x += self.knockback_vx * dt
        self.y += self.knockback_vy * dt
        self.knockback_vx *= 0.85
        self.knockback_vy *= 0.85
        if abs(self.knockback_vx) < 5:
            self.knockback_vx = 0
        if abs(self.knockback_vy) < 5:
            self.knockback_vy = 0

        if self.dungeon:
            self.x, self.y = self.dungeon.resolve_collision(self.x, self.y, self.radius)

        if self.invincible_timer > 0:
            self.invincible_timer -= dt

        if self.hp_regen > 0:
            self.hp = min(self.max_hp, self.hp + self.hp_regen * dt)

        # 大招冷却恢复
        if not self.ultimate_ready:
            self.ultimate_charge += self.ultimate_regen_rate * dt
            if self.ultimate_charge >= self.ultimate_cooldown_max:
                self.ultimate_charge = self.ultimate_cooldown_max
                self.ultimate_ready = True

        # 技能冷却
        if not self.skill_ready:
            self.skill_cooldown -= dt
            if self.skill_cooldown <= 0:
                self.skill_cooldown = 0
                self.skill_ready = True

        # Buff 计时
        if self.buff_attack_rate_timer > 0:
            self.buff_attack_rate_timer -= dt
            if self.buff_attack_rate_timer <= 0:
                self.buff_attack_rate = 0.0
        if self.buff_invincible_timer > 0:
            self.buff_invincible_timer -= dt

        # 残影衰减
        new_trail = []
        for tx, ty, tlife in self.dash_trail:
            tlife -= dt
            if tlife > 0:
                new_trail.append((tx, ty, tlife))
        self.dash_trail = new_trail

    def charge_ultimate_on_hit(self):
        if not self.ultimate_ready:
            self.ultimate_charge += self.ultimate_cooldown_max * 0.003
            if self.ultimate_charge >= self.ultimate_cooldown_max:
                self.ultimate_charge = self.ultimate_cooldown_max
                self.ultimate_ready = True

    def charge_ultimate_on_kill(self):
        self.kills += 1
        if not self.ultimate_ready:
            self.ultimate_charge += self.ultimate_cooldown_max * 0.015
            if self.ultimate_charge >= self.ultimate_cooldown_max:
                self.ultimate_charge = self.ultimate_cooldown_max
                self.ultimate_ready = True

    def use_ultimate(self):
        if self.ultimate_ready:
            self.ultimate_ready = False
            self.ultimate_charge = 0.0
            return True
        return False

    def get_ultimate_progress(self):
        return self.ultimate_charge / self.ultimate_cooldown_max

    def set_movement(self, dx, dy):
        self.move_dx = dx
        self.move_dy = dy

    def use_skill(self):
        if self.skill_ready:
            self.skill_ready = False
            self.skill_cooldown = self.skill_cooldown_max
            return True
        return False

    def get_skill_progress(self):
        if self.skill_ready:
            return 1.0
        return 1.0 - (self.skill_cooldown / self.skill_cooldown_max)

    def take_damage(self, damage, source_x, source_y):
        if self.invincible_timer > 0 or self.buff_invincible_timer > 0:
            return 0
        actual_damage = max(1, damage * self.difficulty_config["player_damage_taken_mult"] * self.damage_taken_mult - self.armor)
        self.hp -= actual_damage
        self.invincible_timer = PLAYER_INVINCIBLE_TIME

        dx = self.x - source_x
        dy = self.y - source_y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.knockback_vx = (dx / dist) * PLAYER_KNOCKBACK_FORCE
            self.knockback_vy = (dy / dist) * PLAYER_KNOCKBACK_FORCE

        # 荆棘反伤
        thorns_damage = 0
        if any(p["id"] == "thorns" for p in self.passives):
            thorns_damage = 15

        if self.hp <= 0:
            # 复活之印
            if any(p["id"] == "revival" for p in self.passives):
                self.passives = [p for p in self.passives if p["id"] != "revival"]
                self.hp = self.max_hp * 0.3
                self.invincible_timer = 2.0
            else:
                self.hp = 0
                self.alive = False

        return thorns_damage

    def gain_exp(self, amount):
        self.exp += amount
        levels_gained = 0
        while self.exp >= self.exp_to_level:
            self.exp -= self.exp_to_level
            self.level += 1
            self.exp_to_level = int(self.exp_to_level * 1.18)
            levels_gained += 1
        return levels_gained

    def gain_coins(self, amount):
        amount = int(amount * self.difficulty_config.get("coin_mult", 1.0))
        self.coins += amount
        self.total_coins += amount

    def get_attract_range(self):
        return EXP_ATTRACT_RANGE + self.attract_bonus

    def get_attack_damage(self):
        config = CHARACTER_CONFIGS[self.character_type]
        return config["attack_damage"] + self.damage_bonus

    def get_attack_rate(self):
        config = CHARACTER_CONFIGS[self.character_type]
        return config["attack_rate"] + self.attack_rate_bonus + self.buff_attack_rate

    def get_attack_range(self):
        config = CHARACTER_CONFIGS[self.character_type]
        return config["attack_range"] + self.range_bonus

    def draw(self, surface, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)

        # 残影
        for tx, ty, tlife in self.dash_trail:
            tsx = int(tx - camera_x)
            tsy = int(ty - camera_y)
            alpha = tlife / 0.15
            r = int(self.radius * alpha * 0.7)
            if r > 0:
                trail_color = tuple(max(0, int(c * alpha * 0.4)) for c in self.color)
                pygame.draw.circle(surface, trail_color, (tsx, tsy), r)

        if self.invincible_timer > 0 and int(self.invincible_timer * 10) % 2 == 0:
            color = YELLOW
        else:
            color = self.color

        # 根据角色类型绘制精细外观
        if self.character_type == "warrior":
            self._draw_warrior(surface, screen_x, screen_y, color)
        elif self.character_type == "mage":
            self._draw_mage(surface, screen_x, screen_y, color)
        elif self.character_type == "archer":
            self._draw_archer(surface, screen_x, screen_y, color)

        # 移动方向指示器
        if self.move_dx != 0 or self.move_dy != 0:
            tip_x = screen_x + int(self.move_dx * (self.radius + 10))
            tip_y = screen_y + int(self.move_dy * (self.radius + 10))
            pygame.draw.circle(surface, YELLOW, (tip_x, tip_y), 3)

        # 血条
        bar_width = 34
        bar_height = 5
        bar_x = screen_x - bar_width // 2
        bar_y = screen_y - self.radius - 14
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, (40, 0, 0), (bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2), border_radius=2)
        pygame.draw.rect(surface, (60, 10, 10), (bar_x, bar_y, bar_width, bar_height), border_radius=2)
        hp_color = RED if hp_ratio < 0.3 else (255, 140, 0) if hp_ratio < 0.6 else (50, 200, 50)
        if hp_ratio > 0:
            pygame.draw.rect(surface, hp_color, (bar_x, bar_y, int(bar_width * hp_ratio), bar_height), border_radius=2)

        # 大招就绪指示
        if self.ultimate_ready:
            glow = int(abs(math.sin(self.anim_timer * 3)) * 4)
            pygame.draw.circle(surface, CYAN, (screen_x, screen_y - self.radius - 20), 5 + glow, 2)
            pygame.draw.circle(surface, WHITE, (screen_x, screen_y - self.radius - 20), 3)

    def _draw_warrior(self, surface, sx, sy, color):
        r = self.radius
        # 身体（方形铠甲感）
        body_rect = pygame.Rect(sx - r, sy - r, r * 2, r * 2)
        pygame.draw.rect(surface, color, body_rect, border_radius=5)
        # 铠甲高光
        pygame.draw.rect(surface, (min(255, color[0] + 40), min(255, color[1] + 20), min(255, color[2] + 20)),
                         (sx - r + 3, sy - r + 3, r - 3, r * 2 - 6), border_radius=3)
        # 边框
        pygame.draw.rect(surface, (180, 180, 180), body_rect, 2, border_radius=5)

        # 头部
        head_y = sy - r - 5
        pygame.draw.circle(surface, (220, 180, 140), (sx, head_y), 8)
        pygame.draw.circle(surface, (180, 140, 100), (sx, head_y), 8, 1)
        # 头盔
        pygame.draw.arc(surface, (150, 150, 160), (sx - 9, head_y - 10, 18, 14), 0, math.pi, 3)
        # 眼睛
        pygame.draw.circle(surface, (50, 50, 50), (sx - 3, head_y - 1), 2)
        pygame.draw.circle(surface, (50, 50, 50), (sx + 3, head_y - 1), 2)

        # 大剑
        sword_angle = self.facing_angle
        sword_len = r + 14
        # 剑身
        tip_x = sx + int(math.cos(sword_angle) * sword_len)
        tip_y = sy + int(math.sin(sword_angle) * sword_len)
        base_x = sx + int(math.cos(sword_angle) * 4)
        base_y = sy + int(math.sin(sword_angle) * 4)
        pygame.draw.line(surface, (200, 210, 220), (base_x, base_y), (tip_x, tip_y), 4)
        pygame.draw.line(surface, (240, 245, 255), (base_x, base_y), (tip_x, tip_y), 2)
        # 剑尖
        pygame.draw.circle(surface, (255, 255, 255), (tip_x, tip_y), 2)
        # 护手
        perp = sword_angle + math.pi / 2
        hx = sx + int(math.cos(sword_angle) * 6)
        hy = sy + int(math.sin(sword_angle) * 6)
        pygame.draw.line(surface, GOLD,
                         (hx + int(math.cos(perp) * 6), hy + int(math.sin(perp) * 6)),
                         (hx - int(math.cos(perp) * 6), hy - int(math.sin(perp) * 6)), 3)

        # 盾牌（背面）
        shield_angle = sword_angle + math.pi * 0.7
        shield_x = sx + int(math.cos(shield_angle) * (r - 2))
        shield_y = sy + int(math.sin(shield_angle) * (r - 2))
        pygame.draw.circle(surface, (100, 100, 120), (shield_x, shield_y), 8)
        pygame.draw.circle(surface, (150, 150, 170), (shield_x, shield_y), 8, 2)
        pygame.draw.circle(surface, GOLD, (shield_x, shield_y), 3)

    def _draw_mage(self, surface, sx, sy, color):
        r = self.radius
        # 法袍身体
        robe_points = [
            (sx, sy - r),
            (sx - r - 3, sy + r + 2),
            (sx - r + 4, sy + r + 5),
            (sx + r - 4, sy + r + 5),
            (sx + r + 3, sy + r + 2),
        ]
        pygame.draw.polygon(surface, color, robe_points)
        pygame.draw.polygon(surface, (min(255, color[0] + 30), min(255, color[1] + 30), min(255, color[2] + 30)),
                            robe_points, 2)

        # 头部
        head_y = sy - r - 4
        pygame.draw.circle(surface, (220, 190, 160), (sx, head_y), 7)
        # 巫师帽
        hat_points = [
            (sx - 9, head_y - 2),
            (sx, head_y - 18),
            (sx + 9, head_y - 2),
        ]
        pygame.draw.polygon(surface, (60, 20, 100), hat_points)
        pygame.draw.polygon(surface, (100, 50, 150), hat_points, 1)
        # 帽沿
        pygame.draw.ellipse(surface, (50, 15, 80), (sx - 10, head_y - 4, 20, 6))
        # 帽子星星
        pygame.draw.circle(surface, GOLD, (sx + 2, head_y - 12), 2)
        # 眼睛（发光）
        pygame.draw.circle(surface, (200, 100, 255), (sx - 2, head_y), 2)
        pygame.draw.circle(surface, (200, 100, 255), (sx + 2, head_y), 2)

        # 法杖
        staff_angle = self.facing_angle - 0.4
        staff_len = r + 16
        staff_base_x = sx + int(math.cos(staff_angle + math.pi) * 4)
        staff_base_y = sy + int(math.sin(staff_angle + math.pi) * 4)
        staff_tip_x = sx + int(math.cos(staff_angle) * staff_len)
        staff_tip_y = sy + int(math.sin(staff_angle) * staff_len)
        pygame.draw.line(surface, (100, 60, 20), (staff_base_x, staff_base_y), (staff_tip_x, staff_tip_y), 3)
        # 法杖宝石
        pygame.draw.circle(surface, (200, 100, 255), (staff_tip_x, staff_tip_y), 5)
        pygame.draw.circle(surface, (255, 180, 255), (staff_tip_x, staff_tip_y), 3)
        # 宝石光晕
        glow_r = 7 + int(math.sin(self.anim_timer * 4) * 2)
        pygame.draw.circle(surface, (150, 50, 200), (staff_tip_x, staff_tip_y), glow_r, 1)

        # 环绕魔法粒子
        for i in range(4):
            angle = self.anim_timer * 2.5 + i * (math.pi * 2 / 4)
            orbit_r = r + 5
            px = sx + int(math.cos(angle) * orbit_r)
            py = sy + int(math.sin(angle) * orbit_r)
            pygame.draw.circle(surface, CYAN, (px, py), 2)

    def _draw_archer(self, surface, sx, sy, color):
        r = self.radius
        # 身体（轻甲，偏瘦）
        body_rect = pygame.Rect(sx - r + 2, sy - r + 2, r * 2 - 4, r * 2 - 4)
        pygame.draw.ellipse(surface, color, body_rect)
        pygame.draw.ellipse(surface, (min(255, color[0] + 40), min(255, color[1] + 40), min(255, color[2] + 20)),
                            body_rect, 2)

        # 头部
        head_y = sy - r - 4
        pygame.draw.circle(surface, (200, 170, 130), (sx, head_y), 7)
        pygame.draw.circle(surface, (160, 130, 90), (sx, head_y), 7, 1)
        # 兜帽
        pygame.draw.arc(surface, (50, 80, 30), (sx - 9, head_y - 9, 18, 14), 0.3, math.pi - 0.3, 3)
        # 眼睛
        pygame.draw.circle(surface, (30, 100, 30), (sx - 3, head_y), 2)
        pygame.draw.circle(surface, (30, 100, 30), (sx + 3, head_y), 2)

        # 弓
        bow_angle = self.facing_angle
        bow_center_x = sx + int(math.cos(bow_angle) * (r + 4))
        bow_center_y = sy + int(math.sin(bow_angle) * (r + 4))
        # 弓臂
        bow_size = 14
        arc_rect = pygame.Rect(bow_center_x - bow_size, bow_center_y - bow_size, bow_size * 2, bow_size * 2)
        start_a = -(bow_angle + 1.2)
        end_a = -(bow_angle - 1.2)
        pygame.draw.arc(surface, (120, 70, 20), arc_rect, start_a, end_a, 3)
        # 弓弦
        top_x = bow_center_x + int(math.cos(bow_angle + 1.2) * bow_size)
        top_y = bow_center_y + int(math.sin(bow_angle + 1.2) * bow_size)
        bot_x = bow_center_x + int(math.cos(bow_angle - 1.2) * bow_size)
        bot_y = bow_center_y + int(math.sin(bow_angle - 1.2) * bow_size)
        pygame.draw.line(surface, (200, 200, 200), (top_x, top_y), (bot_x, bot_y), 1)
        # 箭矢（已搭好的）
        arrow_tip_x = bow_center_x + int(math.cos(bow_angle) * (bow_size + 6))
        arrow_tip_y = bow_center_y + int(math.sin(bow_angle) * (bow_size + 6))
        arrow_tail_x = bow_center_x - int(math.cos(bow_angle) * 4)
        arrow_tail_y = bow_center_y - int(math.sin(bow_angle) * 4)
        pygame.draw.line(surface, (180, 160, 100), (arrow_tail_x, arrow_tail_y), (arrow_tip_x, arrow_tip_y), 2)
        pygame.draw.circle(surface, (200, 200, 200), (arrow_tip_x, arrow_tip_y), 2)

        # 箭袋（背后）
        quiver_x = sx - int(math.cos(bow_angle) * (r - 4))
        quiver_y = sy - int(math.sin(bow_angle) * (r - 4))
        pygame.draw.rect(surface, (80, 50, 20), (quiver_x - 3, quiver_y - 8, 6, 16), border_radius=2)
        # 箭头露出
        for i in range(3):
            pygame.draw.line(surface, (180, 180, 180), (quiver_x - 2 + i * 2, quiver_y - 8),
                             (quiver_x - 2 + i * 2, quiver_y - 11), 1)
