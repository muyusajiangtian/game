import math
import random
import pygame
from settings import CHARACTER_CONFIGS, SCREEN_WIDTH, SCREEN_HEIGHT, CYAN, ICE_BLUE, GREEN, YELLOW, WHITE


class SkillEffect:
    def __init__(self, x, y, duration):
        self.x = x
        self.y = y
        self.timer = 0
        self.duration = duration
        self.alive = True

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.duration:
            self.alive = False

    def draw(self, surface, camera_x, camera_y):
        pass


class ShieldBashEffect(SkillEffect):
    def __init__(self, x, y, radius):
        super().__init__(x, y, 0.4)
        self.radius = radius

    def draw(self, surface, camera_x, camera_y):
        sx = int(self.x - camera_x)
        sy = int(self.y - camera_y)
        progress = self.timer / self.duration
        alpha = 1.0 - progress
        r = int(self.radius * (0.5 + 0.5 * progress))
        color = (int(255 * alpha), int(200 * alpha), int(50 * alpha))
        if r > 3:
            pygame.draw.circle(surface, color, (sx, sy), r, 3)
            pygame.draw.circle(surface, (int(255 * alpha), int(255 * alpha), int(100 * alpha)), (sx, sy), int(r * 0.6), 2)


class FrostNovaEffect(SkillEffect):
    def __init__(self, x, y, radius):
        super().__init__(x, y, 0.6)
        self.radius = radius

    def draw(self, surface, camera_x, camera_y):
        sx = int(self.x - camera_x)
        sy = int(self.y - camera_y)
        progress = self.timer / self.duration
        alpha = 1.0 - progress
        r = int(self.radius * (0.3 + 0.7 * progress))
        color = (int(100 * alpha), int(200 * alpha), int(255 * alpha))
        if r > 3:
            pygame.draw.circle(surface, color, (sx, sy), r, 2)
            for i in range(8):
                angle = progress * math.pi * 4 + i * (math.pi / 4)
                px = sx + int(math.cos(angle) * r * 0.7)
                py = sy + int(math.sin(angle) * r * 0.7)
                pygame.draw.circle(surface, ICE_BLUE, (px, py), max(1, int(3 * alpha)))


class DodgeRollEffect(SkillEffect):
    def __init__(self, x, y, end_x, end_y):
        super().__init__(x, y, 0.3)
        self.end_x = end_x
        self.end_y = end_y

    def draw(self, surface, camera_x, camera_y):
        progress = self.timer / self.duration
        alpha = 1.0 - progress
        for i in range(5):
            t = i / 5.0
            px = int(self.x + (self.end_x - self.x) * t - camera_x)
            py = int(self.y + (self.end_y - self.y) * t - camera_y)
            r = max(1, int(4 * alpha * (1 - t)))
            color = (int(50 * alpha), int(200 * alpha), int(50 * alpha))
            pygame.draw.circle(surface, color, (px, py), r)


class SkillSystem:
    def __init__(self):
        self.effects = []

    def activate(self, player, enemies, particles, on_kill_callback=None):
        if not player.use_skill():
            return False

        if player.character_type == "warrior":
            self._warrior_skill(player, enemies, particles, on_kill_callback)
        elif player.character_type == "mage":
            self._mage_skill(player, enemies, particles, on_kill_callback)
        elif player.character_type == "archer":
            self._archer_skill(player, particles)

        return True

    def _warrior_skill(self, player, enemies, particles, on_kill_callback):
        config = CHARACTER_CONFIGS["warrior"]
        damage = config["skill_damage"] + player.damage_bonus
        skill_range = config["skill_range"]

        dx = player.move_dx
        dy = player.move_dy
        if dx == 0 and dy == 0:
            dx = math.cos(player.facing_angle)
            dy = math.sin(player.facing_angle)

        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            dx /= dist
            dy /= dist

        dash_dist = 80
        step_size = 4
        steps = int(dash_dist / step_size)
        for _ in range(steps):
            player.x += dx * step_size
            player.y += dy * step_size
            if player.dungeon:
                new_x, new_y = player.dungeon.resolve_collision(player.x, player.y, player.radius)
                if abs(new_x - player.x) > 1 or abs(new_y - player.y) > 1:
                    player.x = new_x
                    player.y = new_y
                    break
                player.x = new_x
                player.y = new_y

        for enemy in enemies:
            if not enemy.alive:
                continue
            ex = enemy.x - player.x
            ey = enemy.y - player.y
            edist = math.sqrt(ex * ex + ey * ey)
            if edist < skill_range:
                if player.dungeon and not player.dungeon.line_of_sight(player.x, player.y, enemy.x, enemy.y):
                    continue
                killed = enemy.take_damage(damage)
                if edist > 0:
                    force = 400
                    enemy.x += (ex / edist) * force * 0.3
                    enemy.y += (ey / edist) * force * 0.3
                    if enemy.dungeon:
                        enemy.x, enemy.y = enemy.dungeon.resolve_collision(enemy.x, enemy.y, enemy.radius)
                if killed and on_kill_callback:
                    on_kill_callback(enemy)

        self.effects.append(ShieldBashEffect(player.x, player.y, skill_range))
        particles.emit_hit_spark(player.x, player.y, color=(255, 200, 50), count=10)

    def _mage_skill(self, player, enemies, particles, on_kill_callback):
        config = CHARACTER_CONFIGS["mage"]
        damage = config["skill_damage"] + player.damage_bonus
        skill_range = config["skill_range"]

        for enemy in enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < skill_range:
                if player.dungeon and not player.dungeon.line_of_sight(player.x, player.y, enemy.x, enemy.y):
                    continue
                killed = enemy.take_damage(damage)
                enemy.apply_slow(0.3, 3.0)
                if killed and on_kill_callback:
                    on_kill_callback(enemy)

        self.effects.append(FrostNovaEffect(player.x, player.y, skill_range))
        particles.emit_hit_spark(player.x, player.y, color=(100, 200, 255), count=15)

    def _archer_skill(self, player, particles):
        dx = player.move_dx
        dy = player.move_dy
        if dx == 0 and dy == 0:
            dx = math.cos(player.facing_angle)
            dy = math.sin(player.facing_angle)

        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            dx /= dist
            dy /= dist

        start_x = player.x
        start_y = player.y
        roll_dist = 120
        step_size = 4
        steps = int(roll_dist / step_size)
        for _ in range(steps):
            player.x += dx * step_size
            player.y += dy * step_size
            if player.dungeon:
                new_x, new_y = player.dungeon.resolve_collision(player.x, player.y, player.radius)
                if abs(new_x - player.x) > 1 or abs(new_y - player.y) > 1:
                    player.x = new_x
                    player.y = new_y
                    break
                player.x = new_x
                player.y = new_y

        player.buff_invincible_timer = 0.5
        player.buff_attack_rate = 3.0
        player.buff_attack_rate_timer = 2.0

        self.effects.append(DodgeRollEffect(start_x, start_y, player.x, player.y))
        particles.emit_trail(player.x, player.y, (100, 255, 100), count=8)

    def update(self, dt):
        for effect in self.effects:
            effect.update(dt)
        self.effects = [e for e in self.effects if e.alive]

    def draw(self, surface, camera_x, camera_y):
        for effect in self.effects:
            effect.draw(surface, camera_x, camera_y)
