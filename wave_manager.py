import random
import math
from enemy import Enemy
from settings import ENEMY_TYPES


class WaveManager:
    def __init__(self, difficulty_config):
        self.difficulty_config = difficulty_config
        self.wave = 1
        self.wave_timer = 0
        self.total_time = 0
        self.floor_number = 1
        self.rooms_cleared = 0

    def reset(self):
        self.wave = 1
        self.wave_timer = 0
        self.total_time = 0
        self.rooms_cleared = 0

    def update(self, dt, player, enemies):
        self.total_time += dt
        self.wave_timer += dt

    def spawn_for_room(self, room, floor_number, dungeon):
        from settings import TILE_SIZE
        area = room.tw * room.th
        base_count = max(3, area // 25)
        floor_bonus = (floor_number - 1) * 2
        count = min(base_count + floor_bonus, 20)
        count = int(count * self.difficulty_config["spawn_rate_mult"])
        count = max(2, count)

        spawned = []
        for _ in range(count):
            enemy_type = self._pick_enemy_type(floor_number)
            spawn_tx = random.randint(room.tx + 2, room.tx + room.tw - 3)
            spawn_ty = random.randint(room.ty + 2, room.ty + room.th - 3)
            spawn_px = spawn_tx * TILE_SIZE + TILE_SIZE // 2
            spawn_py = spawn_ty * TILE_SIZE + TILE_SIZE // 2
            enemy = Enemy(spawn_px, spawn_py, enemy_type, self.difficulty_config)
            enemy.dungeon = dungeon

            scale = 1.0 + (floor_number - 1) * 0.15
            enemy.max_hp = int(enemy.max_hp * scale)
            enemy.hp = enemy.max_hp
            enemy.damage = int(enemy.damage * (1.0 + (floor_number - 1) * 0.1))
            enemy.speed = int(enemy.speed * min(1.4, 1.0 + (floor_number - 1) * 0.03))
            spawned.append(enemy)

        return spawned

    def spawn_boss_for_room(self, room, floor_number, dungeon):
        from settings import TILE_SIZE
        boss_type = self._pick_boss_type(floor_number)
        spawn_px = room.center_px
        spawn_py = room.center_py
        boss = Enemy(spawn_px, spawn_py, boss_type, self.difficulty_config)
        boss.dungeon = dungeon

        scale = 1.0 + (floor_number - 1) * 0.2
        boss.max_hp = int(boss.max_hp * scale)
        boss.hp = boss.max_hp
        boss.damage = int(boss.damage * (1.0 + (floor_number - 1) * 0.1))

        extra = self.spawn_for_room(room, floor_number, dungeon)
        extra_count = min(3, len(extra))
        return [boss] + extra[:extra_count]

    def on_room_cleared(self):
        self.rooms_cleared += 1
        self.wave = 1 + self.rooms_cleared // 3

    def _pick_boss_type(self, floor_number):
        if floor_number >= 5:
            return random.choice(["boss_golem", "boss_vampire", "boss_dragon"])
        elif floor_number >= 3:
            return random.choice(["boss_golem", "boss_vampire", "boss_dragon"])
        else:
            return random.choice(["boss_golem", "boss_vampire"])

    def _pick_enemy_type(self, floor_number):
        elite_mult = self.difficulty_config["elite_chance_mult"]

        if floor_number <= 1:
            choices = ["zombie", "zombie", "zombie", "bat", "slime"]
            if random.random() < 0.05 * elite_mult:
                return "elite_zombie"
            return random.choice(choices)
        elif floor_number <= 2:
            choices = ["zombie", "bat", "skeleton", "ghost", "slime"]
            if random.random() < 0.1 * elite_mult:
                return random.choice(["elite_zombie", "elite_bat"])
            return random.choice(choices)
        elif floor_number <= 4:
            choices = ["zombie", "bat", "skeleton", "ghost", "slime", "necromancer"]
            if random.random() < 0.15 * elite_mult:
                return random.choice(["elite_zombie", "elite_bat", "elite_ghost"])
            return random.choice(choices)
        else:
            choices = ["skeleton", "ghost", "slime", "necromancer", "bat"]
            if random.random() < 0.25 * elite_mult:
                return random.choice(["elite_zombie", "elite_bat", "elite_ghost"])
            return random.choice(choices)
