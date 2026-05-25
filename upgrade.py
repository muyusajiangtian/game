import random


UPGRADES = [
    {
        "name": "伤害提升",
        "description": "武器伤害 +5",
        "category": "weapon",
        "apply": lambda player, weapon: setattr(weapon, 'damage', weapon.damage + 5),
    },
    {
        "name": "射速提升",
        "description": "射速 +0.5发/秒",
        "category": "weapon",
        "apply": lambda player, weapon: setattr(weapon, 'fire_rate', weapon.fire_rate + 0.5),
    },
    {
        "name": "射程提升",
        "description": "射程 +80",
        "category": "weapon",
        "apply": lambda player, weapon: setattr(weapon, 'range', weapon.range + 80),
    },
    {
        "name": "移动加速",
        "description": "移速 +30",
        "category": "player",
        "apply": lambda player, weapon: setattr(player, 'speed_bonus', player.speed_bonus + 30),
    },
    {
        "name": "生命上限",
        "description": "最大生命 +25",
        "category": "player",
        "apply": lambda player, weapon: (
            setattr(player, 'max_hp', player.max_hp + 25),
            setattr(player, 'hp', player.hp + 25),
        ),
    },
    {
        "name": "生命恢复",
        "description": "每秒恢复 +1 HP",
        "category": "player",
        "apply": lambda player, weapon: setattr(player, 'hp_regen', player.hp_regen + 1),
    },
    {
        "name": "拾取范围",
        "description": "经验拾取范围 +50",
        "category": "player",
        "apply": lambda player, weapon: setattr(player, 'attract_bonus', player.attract_bonus + 50),
    },
    {
        "name": "护甲强化",
        "description": "减伤 +3",
        "category": "player",
        "apply": lambda player, weapon: setattr(player, 'armor', player.armor + 3),
    },
]


class UpgradeSystem:
    def __init__(self):
        self.choosing = False
        self.choices = []

    def start_choice(self):
        self.choosing = True
        self.choices = random.sample(UPGRADES, min(3, len(UPGRADES)))

    def select(self, index, player, weapon):
        if 0 <= index < len(self.choices):
            self.choices[index]["apply"](player, weapon)
            self.choosing = False
            self.choices = []
            return True
        return False
