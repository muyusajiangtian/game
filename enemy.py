import pygame
import math
import random
from settings import ENEMY_TYPES, SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, RED, YELLOW, CYAN, PURPLE, ORANGE, GOLD, GREEN


class EnemyProjectile:
    """敌人远程投射物"""
    def __init__(self, x, y, target_x, target_y, damage, speed=200):
        self.x = x
        self.y = y
        self.damage = damage
        self.speed = speed
        self.radius = 5
        self.alive = True
        self.lifetime = 3.0
        self.dungeon = None

        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.vx = (dx / dist) * speed
            self.vy = (dy / dist) * speed
        else:
            self.vx = 0
            self.vy = speed

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
        if self.dungeon and self.dungeon.is_solid(self.x, self.y):
            self.alive = False

    def check_hit_player(self, player):
        dx = self.x - player.x
        dy = self.y - player.y
        dist = math.sqrt(dx * dx + dy * dy)
        return dist < (self.radius + player.radius)

    def draw(self, surface, camera_x, camera_y):
        sx = int(self.x - camera_x)
        sy = int(self.y - camera_y)
        if sx < -30 or sx > SCREEN_WIDTH + 30 or sy < -30 or sy > SCREEN_HEIGHT + 30:
            return
        pygame.draw.circle(surface, PURPLE, (sx, sy), self.radius)
        pygame.draw.circle(surface, (200, 100, 255), (sx, sy), self.radius - 2)


class Enemy:
    def __init__(self, x, y, enemy_type, difficulty_config):
        self.x = x
        self.y = y
        self.dungeon = None
        config = ENEMY_TYPES[enemy_type]
        self.enemy_type = enemy_type
        self.max_hp = int(config["hp"] * difficulty_config["enemy_hp_mult"])
        self.hp = self.max_hp
        self.damage = int(config["damage"] * difficulty_config["enemy_damage_mult"])
        self.speed = config["speed"]
        self.base_speed = config["speed"]
        self.radius = config["radius"]
        self.exp_value = int(config["exp"] * difficulty_config.get("exp_mult", 1.0))
        self.coin_value = config.get("coin_drop", 1)
        self.color = config["color"]
        self.alive = True
        self.is_boss = enemy_type.startswith("boss_")
        self.is_elite = enemy_type.startswith("elite_")
        self.hit_flash_timer = 0
        self.ai_type = config.get("ai", "chase")
        self.difficulty_config = difficulty_config

        # AI状态
        self.ai_timer = 0
        self.ai_state = "normal"
        self.orbit_angle = random.uniform(0, math.pi * 2)
        self.charge_target_x = 0
        self.charge_target_y = 0
        self.charge_speed = 0
        self.attack_cooldown = config.get("attack_cooldown", 2.0)
        self.attack_timer = self.attack_cooldown
        self.attack_range = config.get("attack_range", 0)
        self.projectiles = []

        # boss特殊状态
        self.slam_cooldown = 3.0
        self.slam_timer = 0
        self.teleport_cooldown = 4.0
        self.teleport_timer = 0
        self.breath_cooldown = 3.5
        self.breath_timer = 0
        self.breath_active = False
        self.breath_angle = 0

        # 动画
        self.anim_timer = random.uniform(0, math.pi * 2)
        self.spawn_anim = 0.3

        # 分裂标记
        self.split_count = config.get("split_count", 0)
        self.is_split_child = False

        # 减速
        self.speed_mult = 1.0
        self.slow_timer = 0.0

    def update(self, dt, player):
        if not self.alive:
            return

        self.anim_timer += dt * 3
        self.ai_timer += dt

        if self.spawn_anim > 0:
            self.spawn_anim -= dt
            return

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

        # 减速计时
        if self.slow_timer > 0:
            self.slow_timer -= dt
            if self.slow_timer <= 0:
                self.speed_mult = 1.0

        # 应用减速到实际速度
        self.speed = self.base_speed * self.speed_mult

        # 更新投射物
        for proj in self.projectiles:
            proj.update(dt)
        self.projectiles = [p for p in self.projectiles if p.alive]

        # AI行为
        if self.ai_type == "chase":
            self._ai_chase(dt, player)
        elif self.ai_type == "swoop":
            self._ai_swoop(dt, player)
        elif self.ai_type == "orbit":
            self._ai_orbit(dt, player)
        elif self.ai_type == "charge":
            self._ai_charge(dt, player)
        elif self.ai_type == "ranged":
            self._ai_ranged(dt, player)
        elif self.ai_type == "split":
            self._ai_chase(dt, player)
        elif self.ai_type == "boss_slam":
            self._ai_boss_slam(dt, player)
        elif self.ai_type == "boss_teleport":
            self._ai_boss_teleport(dt, player)
        elif self.ai_type == "boss_breath":
            self._ai_boss_breath(dt, player)

        if self.dungeon:
            self.x, self.y = self.dungeon.resolve_collision(self.x, self.y, self.radius)

    def _ai_chase(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed * dt
            self.y += (dy / dist) * self.speed * dt

    def _ai_swoop(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        if self.ai_state == "normal":
            if dist > 0:
                self.x += (dx / dist) * self.speed * 0.7 * dt
                self.y += (dy / dist) * self.speed * 0.7 * dt
            if dist < 200 and self.ai_timer > 1.5:
                self.ai_state = "swooping"
                self.ai_timer = 0
                self.charge_target_x = player.x
                self.charge_target_y = player.y
        elif self.ai_state == "swooping":
            cdx = self.charge_target_x - self.x
            cdy = self.charge_target_y - self.y
            cdist = math.sqrt(cdx * cdx + cdy * cdy)
            if cdist > 10:
                self.x += (cdx / cdist) * self.speed * 2.5 * dt
                self.y += (cdy / cdist) * self.speed * 2.5 * dt
            else:
                self.ai_state = "normal"
                self.ai_timer = 0

    def _ai_orbit(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        orbit_dist = 120
        self.orbit_angle += self.speed * 0.008 * dt

        target_x = player.x + math.cos(self.orbit_angle) * orbit_dist
        target_y = player.y + math.sin(self.orbit_angle) * orbit_dist

        tdx = target_x - self.x
        tdy = target_y - self.y
        tdist = math.sqrt(tdx * tdx + tdy * tdy)
        if tdist > 0:
            move_speed = self.speed * 1.5 if dist > orbit_dist * 1.5 else self.speed
            self.x += (tdx / tdist) * move_speed * dt
            self.y += (tdy / tdist) * move_speed * dt

    def _ai_charge(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        if self.ai_state == "normal":
            if dist > 0:
                self.x += (dx / dist) * self.speed * 0.5 * dt
                self.y += (dy / dist) * self.speed * 0.5 * dt
            if dist < 250 and self.ai_timer > 2.0:
                self.ai_state = "winding_up"
                self.ai_timer = 0
        elif self.ai_state == "winding_up":
            if self.ai_timer > 0.5:
                self.ai_state = "charging"
                self.ai_timer = 0
                self.charge_target_x = player.x
                self.charge_target_y = player.y
                self.charge_speed = self.speed * 4
        elif self.ai_state == "charging":
            cdx = self.charge_target_x - self.x
            cdy = self.charge_target_y - self.y
            cdist = math.sqrt(cdx * cdx + cdy * cdy)
            if cdist > 15:
                self.x += (cdx / cdist) * self.charge_speed * dt
                self.y += (cdy / cdist) * self.charge_speed * dt
            else:
                self.ai_state = "normal"
                self.ai_timer = 0

    def _ai_ranged(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        preferred_dist = self.attack_range * 0.8
        if dist < preferred_dist - 30:
            if dist > 0:
                self.x -= (dx / dist) * self.speed * dt
                self.y -= (dy / dist) * self.speed * dt
        elif dist > preferred_dist + 50:
            if dist > 0:
                self.x += (dx / dist) * self.speed * dt
                self.y += (dy / dist) * self.speed * dt

        self.attack_timer -= dt
        if self.attack_timer <= 0 and dist < self.attack_range:
            self.attack_timer = self.attack_cooldown
            proj = EnemyProjectile(self.x, self.y, player.x, player.y, self.damage)
            proj.dungeon = self.dungeon
            self.projectiles.append(proj)

    def _ai_boss_slam(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        self.slam_timer += dt
        if self.ai_state == "normal":
            if dist > 0:
                self.x += (dx / dist) * self.speed * dt
                self.y += (dy / dist) * self.speed * dt
            if self.slam_timer > self.slam_cooldown and dist < 150:
                self.ai_state = "slam_wind"
                self.slam_timer = 0
                self.ai_timer = 0
        elif self.ai_state == "slam_wind":
            if self.ai_timer > 0.8:
                self.ai_state = "normal"
                self.slam_timer = 0

    def _ai_boss_teleport(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        self.teleport_timer += dt
        if self.ai_state == "normal":
            if dist > 0:
                self.x += (dx / dist) * self.speed * dt
                self.y += (dy / dist) * self.speed * dt
            if self.teleport_timer > self.teleport_cooldown:
                angle = random.uniform(0, math.pi * 2)
                tp_dist = random.uniform(80, 150)
                self.x = player.x + math.cos(angle) * tp_dist
                self.y = player.y + math.sin(angle) * tp_dist
                self.teleport_timer = 0

    def _ai_boss_breath(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        self.breath_timer += dt
        if self.ai_state == "normal":
            if dist > 0:
                self.x += (dx / dist) * self.speed * dt
                self.y += (dy / dist) * self.speed * dt
            if self.breath_timer > self.breath_cooldown and dist < 300:
                self.ai_state = "breathing"
                self.breath_timer = 0
                self.ai_timer = 0
                self.breath_angle = math.atan2(dy, dx)
        elif self.ai_state == "breathing":
            if self.ai_timer > 1.5:
                self.ai_state = "normal"
                self.breath_timer = 0

    def get_breath_damage_zone(self):
        if self.ai_state == "breathing":
            return (self.x, self.y, self.breath_angle, 200, math.radians(45))
        return None

    def get_slam_damage(self):
        if self.ai_state == "slam_wind" and self.ai_timer > 0.7 and self.ai_timer < 0.85:
            return True
        return False

    def apply_slow(self, mult, duration):
        self.speed_mult = mult
        self.slow_timer = duration

    def take_damage(self, damage):
        self.hp -= damage
        self.hit_flash_timer = 0.12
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

        if (screen_x < -60 or screen_x > SCREEN_WIDTH + 60 or
                screen_y < -60 or screen_y > SCREEN_HEIGHT + 60):
            return

        # 出生动画
        if self.spawn_anim > 0:
            progress = 1.0 - (self.spawn_anim / 0.3)
            r = int(self.radius * progress)
            pygame.draw.circle(surface, self.color, (screen_x, screen_y), max(1, r))
            return

        color = WHITE if self.hit_flash_timer > 0 else self.color

        # 根据类型绘制不同外观
        self._draw_body(surface, screen_x, screen_y, color)

        # 精英/boss标识
        if self.is_boss:
            pulse = 1.0 + math.sin(self.anim_timer) * 0.1
            r = int((self.radius + 4) * pulse)
            pygame.draw.circle(surface, RED, (screen_x, screen_y), r, 2)
            pygame.draw.circle(surface, GOLD, (screen_x, screen_y), r + 2, 1)
        elif self.is_elite:
            pygame.draw.circle(surface, ORANGE, (screen_x, screen_y), self.radius + 3, 2)

        # 充能指示器（冲锋中）
        if self.ai_state == "winding_up":
            progress = self.ai_timer / 0.5
            pygame.draw.circle(surface, RED, (screen_x, screen_y), int(self.radius * 1.5 * progress), 2)
        elif self.ai_state == "breathing":
            zone = self.get_breath_damage_zone()
            if zone:
                _, _, angle, length, spread = zone
                for i in range(5):
                    a = angle + random.uniform(-spread, spread)
                    dist = random.uniform(20, length)
                    px = screen_x + int(math.cos(a) * dist)
                    py = screen_y + int(math.sin(a) * dist)
                    pygame.draw.circle(surface, (255, 100, 0), (px, py), random.randint(2, 5))

        # 血条
        if self.hp < self.max_hp:
            bar_width = max(self.radius * 2, 20)
            bar_height = 3 if not self.is_boss else 5
            bar_x = screen_x - bar_width // 2
            bar_y = screen_y - self.radius - 10
            hp_ratio = self.hp / self.max_hp
            pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
            hp_color = RED if hp_ratio < 0.3 else ORANGE if hp_ratio < 0.6 else GREEN
            pygame.draw.rect(surface, hp_color, (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))

        # 绘制投射物
        for proj in self.projectiles:
            proj.draw(surface, camera_x, camera_y)

    def _draw_body(self, surface, sx, sy, color):
        r = self.radius
        if self.enemy_type == "zombie" or self.enemy_type == "elite_zombie":
            # 僵尸 - 人形，破损衣服
            # 身体
            body_color = color if self.enemy_type == "zombie" else (180, 30, 30)
            pygame.draw.ellipse(surface, body_color, (sx - r + 2, sy - r + 4, r * 2 - 4, r * 2 - 4))
            # 头
            head_y = sy - r + 2
            pygame.draw.circle(surface, (120, 150, 80), (sx, head_y), r // 2 + 1)
            # 红眼
            pygame.draw.circle(surface, (255, 0, 0), (sx - 3, head_y - 1), 2)
            pygame.draw.circle(surface, (255, 0, 0), (sx + 3, head_y - 1), 2)
            # 嘴（锯齿）
            pygame.draw.line(surface, (80, 0, 0), (sx - 4, head_y + 3), (sx + 4, head_y + 3), 1)
            # 手臂（伸出来）
            arm_y = sy + 2
            pygame.draw.line(surface, (100, 130, 60), (sx - r, arm_y), (sx - r - 6, arm_y - 4), 3)
            pygame.draw.line(surface, (100, 130, 60), (sx + r, arm_y), (sx + r + 6, arm_y - 4), 3)
            # 破烂衣服痕迹
            pygame.draw.line(surface, (60, 80, 40), (sx - 3, sy + 2), (sx - 5, sy + r - 2), 1)
            pygame.draw.line(surface, (60, 80, 40), (sx + 2, sy + 3), (sx + 4, sy + r - 1), 1)

        elif self.enemy_type in ("bat", "elite_bat"):
            # 蝙蝠 - 更精细的翅膀和身体
            wing_offset = int(math.sin(self.anim_timer * 6) * 5)
            # 翅膀
            left_wing = [
                (sx - 3, sy),
                (sx - r - 10, sy - 8 + wing_offset),
                (sx - r - 12, sy - 2 + wing_offset),
                (sx - r - 8, sy + 4 + wing_offset // 2),
                (sx - r, sy + 2),
            ]
            right_wing = [
                (sx + 3, sy),
                (sx + r + 10, sy - 8 + wing_offset),
                (sx + r + 12, sy - 2 + wing_offset),
                (sx + r + 8, sy + 4 + wing_offset // 2),
                (sx + r, sy + 2),
            ]
            wing_color = color if self.enemy_type == "bat" else (255, 120, 0)
            pygame.draw.polygon(surface, wing_color, left_wing)
            pygame.draw.polygon(surface, wing_color, right_wing)
            # 身体
            pygame.draw.ellipse(surface, (40, 20, 50), (sx - 5, sy - 5, 10, 12))
            # 耳朵
            pygame.draw.polygon(surface, (50, 30, 60), [(sx - 3, sy - 5), (sx - 5, sy - 11), (sx - 1, sy - 6)])
            pygame.draw.polygon(surface, (50, 30, 60), [(sx + 3, sy - 5), (sx + 5, sy - 11), (sx + 1, sy - 6)])
            # 眼睛
            eye_color = (255, 50, 50) if self.enemy_type == "elite_bat" else (255, 200, 0)
            pygame.draw.circle(surface, eye_color, (sx - 2, sy - 1), 2)
            pygame.draw.circle(surface, eye_color, (sx + 2, sy - 1), 2)

        elif self.enemy_type == "skeleton":
            # 骷髅 - 骨架形态
            # 头骨
            pygame.draw.circle(surface, (230, 220, 200), (sx, sy - r // 2), r // 2 + 2)
            # 眼窝
            pygame.draw.circle(surface, (30, 30, 30), (sx - 3, sy - r // 2 - 1), 3)
            pygame.draw.circle(surface, (30, 30, 30), (sx + 3, sy - r // 2 - 1), 3)
            # 鼻孔
            pygame.draw.polygon(surface, (30, 30, 30), [(sx, sy - r // 2 + 2), (sx - 1, sy - r // 2 + 4), (sx + 1, sy - r // 2 + 4)])
            # 牙齿
            for i in range(4):
                tx = sx - 3 + i * 2
                pygame.draw.line(surface, (200, 200, 190), (tx, sy - r // 2 + 5), (tx, sy - r // 2 + 7), 1)
            # 脊椎
            pygame.draw.line(surface, (200, 190, 170), (sx, sy - r // 2 + 6), (sx, sy + r - 2), 2)
            # 肋骨
            for i in range(3):
                rib_y = sy - 1 + i * 4
                pygame.draw.arc(surface, (190, 180, 160), (sx - 6, rib_y - 2, 6, 4), 0, math.pi, 1)
                pygame.draw.arc(surface, (190, 180, 160), (sx, rib_y - 2, 6, 4), 0, math.pi, 1)
            # 手臂骨
            pygame.draw.line(surface, (200, 190, 170), (sx - 2, sy), (sx - r - 4, sy - 4), 2)
            pygame.draw.line(surface, (200, 190, 170), (sx + 2, sy), (sx + r + 4, sy - 4), 2)

        elif self.enemy_type in ("ghost", "elite_ghost"):
            # 幽灵 - 飘浮半透明
            bob = int(math.sin(self.anim_timer * 2) * 4)
            ghost_y = sy + bob
            # 主体（水滴形）
            pygame.draw.circle(surface, color, (sx, ghost_y - 3), r - 2)
            # 下半身（波浪形尾巴）
            tail_points = [(sx - r + 2, ghost_y + 2)]
            for i in range(5):
                tx = sx - r + 2 + i * ((r * 2 - 4) // 4)
                ty = ghost_y + r - 2 + int(math.sin(self.anim_timer * 3 + i * 1.2) * 3)
                tail_points.append((tx, ty))
            tail_points.append((sx + r - 2, ghost_y + 2))
            pygame.draw.polygon(surface, color, tail_points)
            # 眼睛（大而空洞）
            eye_color = (255, 255, 255) if self.enemy_type == "ghost" else (200, 220, 255)
            pygame.draw.circle(surface, eye_color, (sx - 4, ghost_y - 4), 4)
            pygame.draw.circle(surface, eye_color, (sx + 4, ghost_y - 4), 4)
            pygame.draw.circle(surface, (20, 20, 40), (sx - 4, ghost_y - 4), 2)
            pygame.draw.circle(surface, (20, 20, 40), (sx + 4, ghost_y - 4), 2)
            # 发光效果
            glow_r = r + 4 + int(math.sin(self.anim_timer * 2) * 2)
            pygame.draw.circle(surface, color, (sx, ghost_y), glow_r, 1)

        elif self.enemy_type == "slime":
            # 史莱姆 - 弹性黏液感
            squish = 1.0 + math.sin(self.anim_timer * 3) * 0.2
            rx = int(r * squish)
            ry = int(r / squish)
            # 身体
            pygame.draw.ellipse(surface, color, (sx - rx, sy - ry + 3, rx * 2, ry * 2))
            # 高光
            highlight_color = (min(255, color[0] + 60), min(255, color[1] + 60), min(255, color[2] + 30))
            pygame.draw.ellipse(surface, highlight_color, (sx - rx // 2, sy - ry + 1, rx, ry // 2))
            # 眼睛（可爱但邪恶）
            eye_squish = max(1, int(3 / squish))
            pygame.draw.ellipse(surface, (255, 255, 255), (sx - 5, sy - 2, 4, eye_squish + 3))
            pygame.draw.ellipse(surface, (255, 255, 255), (sx + 1, sy - 2, 4, eye_squish + 3))
            pygame.draw.circle(surface, (20, 20, 20), (sx - 3, sy), 2)
            pygame.draw.circle(surface, (20, 20, 20), (sx + 3, sy), 2)
            # 黏液滴
            drip_y = sy + ry + 2 + int(math.sin(self.anim_timer * 2 + 1) * 2)
            pygame.draw.circle(surface, color, (sx - 3, drip_y), 2)

        elif self.enemy_type == "necromancer":
            # 亡灵法师 - 暗色斗篷 + 法球
            # 斗篷身体
            cloak_points = [
                (sx, sy - r - 2),
                (sx - r - 4, sy + r),
                (sx - r + 2, sy + r + 3),
                (sx + r - 2, sy + r + 3),
                (sx + r + 4, sy + r),
            ]
            pygame.draw.polygon(surface, (40, 0, 60), cloak_points)
            pygame.draw.polygon(surface, (70, 20, 100), cloak_points, 2)
            # 兜帽
            pygame.draw.arc(surface, (50, 10, 80), (sx - 8, sy - r - 6, 16, 12), 0, math.pi, 3)
            # 发光眼睛
            glow = int(abs(math.sin(self.anim_timer * 3)) * 2)
            pygame.draw.circle(surface, (255, 0, 255), (sx - 3, sy - r + 5), 3 + glow)
            pygame.draw.circle(surface, (255, 0, 255), (sx + 3, sy - r + 5), 3 + glow)
            pygame.draw.circle(surface, (255, 200, 255), (sx - 3, sy - r + 5), 2)
            pygame.draw.circle(surface, (255, 200, 255), (sx + 3, sy - r + 5), 2)
            # 悬浮法球
            orb_angle = self.anim_timer * 2
            for i in range(3):
                a = orb_angle + i * (math.pi * 2 / 3)
                ox = sx + int(math.cos(a) * (r + 6))
                oy = sy + int(math.sin(a) * (r + 6))
                pygame.draw.circle(surface, (180, 0, 220), (ox, oy), 3)
                pygame.draw.circle(surface, (255, 100, 255), (ox, oy), 2)

        elif "boss_golem" in self.enemy_type:
            # 石头魔像 - 巨大岩石身体
            # 主体（不规则岩石形状）
            body_points = [
                (sx - r + 4, sy - r + 2),
                (sx - r - 2, sy - 4),
                (sx - r + 2, sy + r - 2),
                (sx + r - 2, sy + r),
                (sx + r + 2, sy - 2),
                (sx + r - 4, sy - r),
            ]
            pygame.draw.polygon(surface, (70, 70, 80), body_points)
            pygame.draw.polygon(surface, (50, 50, 60), body_points, 3)
            # 岩石裂缝纹理
            pygame.draw.line(surface, (40, 40, 45), (sx - 8, sy - 10), (sx + 5, sy + 8), 2)
            pygame.draw.line(surface, (40, 40, 45), (sx + 3, sy - 12), (sx - 5, sy + 5), 1)
            pygame.draw.line(surface, (40, 40, 45), (sx - 12, sy + 3), (sx + 8, sy - 3), 1)
            # 发光裂缝
            pygame.draw.line(surface, (255, 100, 0), (sx - 5, sy - 5), (sx + 2, sy + 3), 1)
            pygame.draw.line(surface, (255, 80, 0), (sx + 5, sy - 8), (sx - 3, sy + 6), 1)
            # 眼睛（岩浆发光）
            pygame.draw.circle(surface, (255, 120, 0), (sx - 8, sy - 6), 5)
            pygame.draw.circle(surface, (255, 200, 50), (sx - 8, sy - 6), 3)
            pygame.draw.circle(surface, (255, 120, 0), (sx + 8, sy - 6), 5)
            pygame.draw.circle(surface, (255, 200, 50), (sx + 8, sy - 6), 3)
            # 手臂（粗壮）
            pygame.draw.rect(surface, (60, 60, 70), (sx - r - 8, sy - 4, 10, 18), border_radius=3)
            pygame.draw.rect(surface, (60, 60, 70), (sx + r - 2, sy - 4, 10, 18), border_radius=3)

        elif "boss_vampire" in self.enemy_type:
            # 吸血鬼 - 优雅暗黑
            # 斗篷/身体
            cape_points = [
                (sx, sy - r + 2),
                (sx - r - 8, sy + r + 4),
                (sx - r, sy + r + 6),
                (sx + r, sy + r + 6),
                (sx + r + 8, sy + r + 4),
            ]
            pygame.draw.polygon(surface, (50, 0, 50), cape_points)
            # 内衬
            inner_points = [
                (sx, sy - r + 6),
                (sx - r + 6, sy + r),
                (sx + r - 6, sy + r),
            ]
            pygame.draw.polygon(surface, (100, 0, 0), inner_points)
            # 头部
            head_y = sy - r
            pygame.draw.circle(surface, (180, 160, 180), (sx, head_y), 10)
            # 发型
            pygame.draw.arc(surface, (30, 0, 30), (sx - 10, head_y - 12, 20, 14), 0, math.pi, 3)
            # 眼睛（红色催眠）
            pygame.draw.circle(surface, (200, 0, 0), (sx - 4, head_y - 1), 3)
            pygame.draw.circle(surface, (200, 0, 0), (sx + 4, head_y - 1), 3)
            pygame.draw.circle(surface, (255, 100, 100), (sx - 4, head_y - 1), 1)
            pygame.draw.circle(surface, (255, 100, 100), (sx + 4, head_y - 1), 1)
            # 獠牙
            pygame.draw.line(surface, WHITE, (sx - 2, head_y + 6), (sx - 2, head_y + 10), 2)
            pygame.draw.line(surface, WHITE, (sx + 2, head_y + 6), (sx + 2, head_y + 10), 2)
            # 蝙蝠翅膀
            wing_y_off = int(math.sin(self.anim_timer * 2) * 3)
            left_wing = [
                (sx - r + 2, sy - 4),
                (sx - r - 14, sy - 16 + wing_y_off),
                (sx - r - 16, sy - 6 + wing_y_off),
                (sx - r - 10, sy + 4 + wing_y_off),
                (sx - r + 2, sy + 2),
            ]
            right_wing = [
                (sx + r - 2, sy - 4),
                (sx + r + 14, sy - 16 + wing_y_off),
                (sx + r + 16, sy - 6 + wing_y_off),
                (sx + r + 10, sy + 4 + wing_y_off),
                (sx + r - 2, sy + 2),
            ]
            pygame.draw.polygon(surface, (60, 0, 60), left_wing)
            pygame.draw.polygon(surface, (60, 0, 60), right_wing)

        elif "boss_dragon" in self.enemy_type:
            # 巨龙 - 鳞片身体 + 角 + 火焰
            # 主体
            pygame.draw.ellipse(surface, color, (sx - r, sy - r + 4, r * 2, r * 2 - 4))
            # 鳞片纹理
            for row in range(3):
                for col in range(4):
                    scale_x = sx - r + 8 + col * (r * 2 - 16) // 4
                    scale_y = sy - r + 10 + row * (r * 2 - 16) // 3
                    scale_color = (min(255, color[0] + 30), color[1], color[2])
                    pygame.draw.arc(surface, scale_color, (scale_x - 3, scale_y - 2, 6, 5), 0, math.pi, 1)
            # 头部
            head_x = sx
            head_y = sy - r + 2
            pygame.draw.circle(surface, (180, 40, 0), (head_x, head_y), r // 2 + 4)
            # 角（大而弯曲）
            pygame.draw.polygon(surface, (100, 20, 0), [
                (head_x - 8, head_y - 6),
                (head_x - 12, head_y - 20),
                (head_x - 14, head_y - 18),
                (head_x - 5, head_y - 4),
            ])
            pygame.draw.polygon(surface, (100, 20, 0), [
                (head_x + 8, head_y - 6),
                (head_x + 12, head_y - 20),
                (head_x + 14, head_y - 18),
                (head_x + 5, head_y - 4),
            ])
            # 火焰眼
            eye_glow = int(abs(math.sin(self.anim_timer * 4)) * 2)
            pygame.draw.circle(surface, (255, 200, 0), (head_x - 6, head_y - 2), 4 + eye_glow)
            pygame.draw.circle(surface, (255, 50, 0), (head_x - 6, head_y - 2), 3)
            pygame.draw.circle(surface, (255, 200, 0), (head_x + 6, head_y - 2), 4 + eye_glow)
            pygame.draw.circle(surface, (255, 50, 0), (head_x + 6, head_y - 2), 3)
            # 鼻烟
            if random.random() < 0.3:
                smoke_x = head_x + random.randint(-3, 3)
                smoke_y = head_y + r // 2 + 2
                pygame.draw.circle(surface, (100, 50, 0), (smoke_x, smoke_y), 2)
            # 尾巴
            tail_points = [
                (sx + r - 4, sy + r - 6),
                (sx + r + 10, sy + r),
                (sx + r + 18, sy + r - 4),
                (sx + r + 14, sy + r - 8),
            ]
            pygame.draw.polygon(surface, color, tail_points)
            # 尾巴尖刺
            pygame.draw.polygon(surface, (150, 30, 0), [
                (sx + r + 16, sy + r - 6),
                (sx + r + 22, sy + r - 10),
                (sx + r + 18, sy + r - 2),
            ])
        else:
            pygame.draw.circle(surface, color, (sx, sy), r)


def spawn_enemy(player_x, player_y, enemy_type, difficulty_config):
    angle = random.uniform(0, 2 * math.pi)
    distance = random.uniform(400, 650)
    x = player_x + math.cos(angle) * distance
    y = player_y + math.sin(angle) * distance
    return Enemy(x, y, enemy_type, difficulty_config)
