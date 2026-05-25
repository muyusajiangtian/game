import random
from enemy import Enemy, spawn_enemy
from settings import WAVE_DURATION, MAX_ENEMIES, BASE_SPAWN_RATE, MIN_SPAWN_RATE


class WaveManager:
    def __init__(self):
        self.wave = 1
        self.wave_timer = 0
        self.spawn_timer = 0
        self.total_time = 0

    def reset(self):
        self.wave = 1
        self.wave_timer = 0
        self.spawn_timer = 0
        self.total_time = 0

    @property
    def spawn_interval(self):
        interval = BASE_SPAWN_RATE - (self.wave - 1) * 0.1
        return max(MIN_SPAWN_RATE, interval)

    def update(self, dt, player, enemies):
        self.total_time += dt
        self.wave_timer += dt
        self.spawn_timer += dt

        # 波次递增
        if self.wave_timer >= WAVE_DURATION:
            self.wave_timer = 0
            self.wave += 1

        # 生成敌人
        if self.spawn_timer >= self.spawn_interval and len(enemies) < MAX_ENEMIES:
            self.spawn_timer = 0
            new_enemies = self._spawn_wave_enemies(player)
            enemies.extend(new_enemies)

    def _spawn_wave_enemies(self, player):
        spawned = []
        # 每次生成的数量随波次增加
        count = min(3 + self.wave // 2, 8)

        for _ in range(count):
            if len(spawned) >= MAX_ENEMIES:
                break
            enemy_type = self._pick_enemy_type()
            enemy = spawn_enemy(player.x, player.y, enemy_type)
            spawned.append(enemy)

        # Boss出现（每5波出一个Boss）
        if self.wave >= 5 and self.wave % 5 == 0 and self.wave_timer < 1.0:
            boss_type = random.choice(["boss_golem", "boss_vampire"])
            boss = spawn_enemy(player.x, player.y, boss_type)
            spawned.append(boss)

        return spawned

    def _pick_enemy_type(self):
        if self.wave <= 2:
            return random.choice(["zombie", "zombie", "bat"])
        elif self.wave <= 4:
            choices = ["zombie", "zombie", "bat", "bat"]
            if random.random() < 0.1:
                choices.append("elite_zombie")
            return random.choice(choices)
        elif self.wave <= 7:
            choices = ["zombie", "bat", "bat"]
            if random.random() < 0.2:
                choices.append("elite_zombie")
            if random.random() < 0.15:
                choices.append("elite_bat")
            return random.choice(choices)
        else:
            choices = ["zombie", "bat"]
            if random.random() < 0.25:
                choices.append("elite_zombie")
            if random.random() < 0.25:
                choices.append("elite_bat")
            return random.choice(choices)
