import math
from bullet import Bullet
from settings import WEAPON_DAMAGE, WEAPON_FIRE_RATE, WEAPON_RANGE, BULLET_MAX


class Weapon:
    def __init__(self):
        self.damage = WEAPON_DAMAGE
        self.fire_rate = WEAPON_FIRE_RATE  # 每秒发射数
        self.range = WEAPON_RANGE
        self.cooldown = 0.0  # 剩余冷却时间

    @property
    def fire_interval(self):
        return 1.0 / self.fire_rate

    def update(self, dt, player, enemies, bullets):
        # 冷却递减
        if self.cooldown > 0:
            self.cooldown -= dt
            return

        # 冷却结束，尝试射击
        if len(bullets) >= BULLET_MAX:
            return

        target = self._find_nearest_enemy(player, enemies)
        if target is None:
            return

        # 发射子弹，重置冷却
        bullet = Bullet(player.x, player.y, target.x, target.y, self.damage)
        bullet.max_range = self.range
        bullets.append(bullet)
        self.cooldown = self.fire_interval

    def _find_nearest_enemy(self, player, enemies):
        nearest = None
        min_dist = self.range
        for enemy in enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < min_dist:
                min_dist = dist
                nearest = enemy
        return nearest
