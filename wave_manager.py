import random
import math
from enemy import Enemy, spawn_enemy
from settings import WAVE_DURATION, MAX_ENEMIES, BASE_SPAWN_RATE, MIN_SPAWN_RATE


class WaveManager:
    def __init__(self, difficulty_config):
        self.difficulty_config = difficulty_config
        self.wave = 1
        self.wave_timer = 0
        self.spawn_timer = 0
        self.total_time = 0
        self.boss_spawned_this_wave = False
        self.wave_transition = 0
        self.wave_announce_timer = 0

    def reset(self):
        self.wave = 1
        self.wave_timer = 0
        self.spawn_timer = 0
        self.total_time = 0
        self.boss_spawned_this_wave = False

    @property
    def spawn_interval(self):
        interval = BASE_SPAWN_RATE - (self.wave - 1) * 0.08
        interval = max(MIN_SPAWN_RATE, interval)
        interval /= self.difficulty_config["spawn_rate_mult"]
        return interval

    @property
    def max_enemies(self):
        base = int(MAX_ENEMIES * self.difficulty_config["max_enemies_mult"])
        return base + self.wave * 2

    @property
    def is_shop_wave(self):
        return self.wave > 1 and (self.wave - 1) % 5 == 0 and self.wave_timer < 5.0

    def update(self, dt, player, enemies):
        self.total_time += dt
        self.wave_timer += dt
        self.spawn_timer += dt

        if self.wave_announce_timer > 0:
            self.wave_announce_timer -= dt

        if self.wave_timer >= WAVE_DURATION:
            self.wave_timer = 0
            self.wave += 1
            self.boss_spawned_this_wave = False
            self.wave_announce_timer = 2.0

        if self.spawn_timer >= self.spawn_interval and len(enemies) < self.max_enemies:
            self.spawn_timer = 0
            new_enemies = self._spawn_wave_enemies(player)
            enemies.extend(new_enemies)

    def _spawn_wave_enemies(self, player):
        spawned = []
        count = min(3 + self.wave // 2, 10)
        count = int(count * self.difficulty_config["spawn_rate_mult"])

        for _ in range(count):
            if len(spawned) >= 12:
                break
            enemy_type = self._pick_enemy_type()
            enemy = spawn_enemy(player.x, player.y, enemy_type, self.difficulty_config)
            # 波次越高敌人越强（线性缩放）
            wave_scale = 1.0 + (self.wave - 1) * 0.05
            enemy.max_hp = int(enemy.max_hp * wave_scale)
            enemy.hp = enemy.max_hp
            enemy.exp_value = int(enemy.exp_value * wave_scale)
            enemy.damage = int(enemy.damage * (1.0 + (self.wave - 1) * 0.03))
            enemy.speed = int(enemy.speed * min(1.3, 1.0 + (self.wave - 1) * 0.02))
            spawned.append(enemy)

        # Boss每5波
        if self.wave >= 5 and self.wave % 5 == 0 and not self.boss_spawned_this_wave and self.wave_timer < 2.0:
            self.boss_spawned_this_wave = True
            boss_type = self._pick_boss_type()
            boss = spawn_enemy(player.x, player.y, boss_type, self.difficulty_config)
            wave_scale = 1.0 + (self.wave - 5) * 0.1
            boss.max_hp = int(boss.max_hp * wave_scale)
            boss.hp = boss.max_hp
            spawned.append(boss)

        return spawned

    def _pick_boss_type(self):
        if self.wave >= 15:
            return random.choice(["boss_golem", "boss_vampire", "boss_dragon"])
        elif self.wave >= 10:
            return random.choice(["boss_golem", "boss_vampire", "boss_dragon"])
        else:
            return random.choice(["boss_golem", "boss_vampire"])

    def _pick_enemy_type(self):
        elite_mult = self.difficulty_config["elite_chance_mult"]

        if self.wave <= 2:
            return random.choice(["zombie", "zombie", "zombie", "bat"])
        elif self.wave <= 4:
            choices = ["zombie", "zombie", "bat", "bat", "skeleton"]
            if random.random() < 0.1 * elite_mult:
                return "elite_zombie"
            return random.choice(choices)
        elif self.wave <= 6:
            choices = ["zombie", "bat", "skeleton", "ghost", "slime"]
            if random.random() < 0.15 * elite_mult:
                return random.choice(["elite_zombie", "elite_bat"])
            return random.choice(choices)
        elif self.wave <= 9:
            choices = ["zombie", "bat", "skeleton", "ghost", "slime", "necromancer"]
            if random.random() < 0.2 * elite_mult:
                return random.choice(["elite_zombie", "elite_bat", "elite_ghost"])
            return random.choice(choices)
        else:
            choices = ["skeleton", "ghost", "slime", "necromancer", "bat"]
            if random.random() < 0.3 * elite_mult:
                return random.choice(["elite_zombie", "elite_bat", "elite_ghost"])
            return random.choice(choices)
