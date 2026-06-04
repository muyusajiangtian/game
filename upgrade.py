import random
from settings import CHARACTER_CONFIGS, SHOP_ITEMS_POOL, SHOP_ITEM_EFFECTS, SHOP_REFRESH_BASE_COST, SHOP_ITEMS_SHOWN


# 升级稀有度颜色
RARITY_COLORS = {
    "common": (200, 200, 200),
    "rare": (100, 150, 255),
    "epic": (200, 100, 255),
    "legendary": (255, 200, 50),
}

RARITY_NAMES = {
    "common": "普通",
    "rare": "稀有",
    "epic": "史诗",
    "legendary": "传说",
}

# 通用升级
COMMON_UPGRADES = [
    {
        "name": "移动加速",
        "description": "移速 +25",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'speed_bonus', player.speed_bonus + 25),
    },
    {
        "name": "生命上限",
        "description": "最大生命 +30",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: (
            setattr(player, 'max_hp', player.max_hp + 30),
            setattr(player, 'hp', player.hp + 30),
        ),
    },
    {
        "name": "生命恢复",
        "description": "每秒恢复 +1 HP",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'hp_regen', player.hp_regen + 1),
    },
    {
        "name": "拾取范围",
        "description": "经验拾取范围 +50",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'attract_bonus', player.attract_bonus + 50),
    },
    {
        "name": "护甲强化",
        "description": "减伤 +3",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'armor', player.armor + 3),
    },
    {
        "name": "强力再生",
        "description": "每秒恢复 +3 HP",
        "category": "player",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'hp_regen', player.hp_regen + 3),
    },
    {
        "name": "磁力场",
        "description": "拾取范围 +120",
        "category": "player",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'attract_bonus', player.attract_bonus + 120),
    },
    {
        "name": "暴击入门",
        "description": "暴击率 +5%",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'crit_chance', player.crit_chance + 0.05),
    },
    {
        "name": "暴击精通",
        "description": "暴击伤害 +50%",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'crit_damage', player.crit_damage + 0.5),
    },
    {
        "name": "大招精通",
        "description": "大招充能速度 +20%",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'ultimate_regen_rate', player.ultimate_regen_rate * 1.2),
    },
    {
        "name": "技能缩减",
        "description": "技能冷却 -15%",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'skill_cooldown_max', player.skill_cooldown_max * 0.85),
    },
    {
        "name": "吸血本能",
        "description": "攻击吸血 +2%",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'lifesteal', player.lifesteal + 0.02),
    },
    {
        "name": "坚韧体魄",
        "description": "受伤减少 10%",
        "category": "player",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'damage_taken_mult', player.damage_taken_mult * 0.9),
    },
    {
        "name": "不朽之躯",
        "description": "最大HP +80，护甲 +5，恢复 +2/s",
        "category": "player",
        "rarity": "legendary",
        "apply": lambda player, weapon: (
            setattr(player, 'max_hp', player.max_hp + 80),
            setattr(player, 'hp', player.hp + 80),
            setattr(player, 'armor', player.armor + 5),
            setattr(player, 'hp_regen', player.hp_regen + 2),
        ),
    },
    {
        "name": "命运之轮",
        "description": "暴击率 +12%，暴击伤害 +30%，吸血 +3%",
        "category": "weapon",
        "rarity": "legendary",
        "apply": lambda player, weapon: (
            setattr(player, 'crit_chance', player.crit_chance + 0.12),
            setattr(player, 'crit_damage', player.crit_damage + 0.3),
            setattr(player, 'lifesteal', player.lifesteal + 0.03),
        ),
    },
]

# 战士专属
WARRIOR_UPGRADES = [
    {
        "name": "力量强化",
        "description": "攻击伤害 +8",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'damage_bonus', player.damage_bonus + 8),
    },
    {
        "name": "狂暴打击",
        "description": "攻速 +0.5/s",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 0.5),
    },
    {
        "name": "巨人之力",
        "description": "最大HP +50，伤害 +5",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'max_hp', player.max_hp + 50),
            setattr(player, 'hp', player.hp + 50),
            setattr(player, 'damage_bonus', player.damage_bonus + 5),
        ),
    },
    {
        "name": "斩击范围",
        "description": "近战范围 +25",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'range_bonus', player.range_bonus + 25),
    },
    {
        "name": "嗜血",
        "description": "攻击回血 +3%",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'lifesteal', player.lifesteal + 0.03),
    },
    {
        "name": "铁壁",
        "description": "护甲 +6，移速 -10",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: (
            setattr(player, 'armor', player.armor + 6),
            setattr(player, 'speed_bonus', player.speed_bonus - 10),
        ),
    },
    {
        "name": "战吼",
        "description": "技能CD -25%，技能伤害范围 +30",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'skill_cooldown_max', player.skill_cooldown_max * 0.75),
            setattr(player, 'range_bonus', player.range_bonus + 30),
        ),
    },
    {
        "name": "狂战士之怒",
        "description": "伤害 +15，攻速 +1/s，受伤 +20%",
        "category": "weapon",
        "rarity": "epic",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_bonus', player.damage_bonus + 15),
            setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 1.0),
            setattr(player, 'damage_taken_mult', player.damage_taken_mult * 1.2),
        ),
    },
    {
        "name": "不屈意志",
        "description": "护甲 +8，HP恢复 +4/s，受伤 -15%",
        "category": "player",
        "rarity": "epic",
        "apply": lambda player, weapon: (
            setattr(player, 'armor', player.armor + 8),
            setattr(player, 'hp_regen', player.hp_regen + 4),
            setattr(player, 'damage_taken_mult', player.damage_taken_mult * 0.85),
        ),
    },
    {
        "name": "毁灭之刃",
        "description": "伤害 +25，暴击率 +15%，斩击范围 +40",
        "category": "weapon",
        "rarity": "legendary",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_bonus', player.damage_bonus + 25),
            setattr(player, 'crit_chance', player.crit_chance + 0.15),
            setattr(player, 'range_bonus', player.range_bonus + 40),
        ),
    },
]

# 法师专属
MAGE_UPGRADES = [
    {
        "name": "法力涌动",
        "description": "法术伤害 +6",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'damage_bonus', player.damage_bonus + 6),
    },
    {
        "name": "施法加速",
        "description": "攻速 +0.8/s",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 0.8),
    },
    {
        "name": "爆炸范围",
        "description": "法术射程 +60",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'range_bonus', player.range_bonus + 60),
    },
    {
        "name": "奥术智慧",
        "description": "大招充能速度 +30%",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'ultimate_regen_rate', player.ultimate_regen_rate * 1.3),
        ),
    },
    {
        "name": "元素掌控",
        "description": "伤害 +5，射程 +40",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_bonus', player.damage_bonus + 5),
            setattr(player, 'range_bonus', player.range_bonus + 40),
        ),
    },
    {
        "name": "魔力护盾",
        "description": "最大HP +30，护甲 +3",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: (
            setattr(player, 'max_hp', player.max_hp + 30),
            setattr(player, 'hp', player.hp + 30),
            setattr(player, 'armor', player.armor + 3),
        ),
    },
    {
        "name": "冰霜掌控",
        "description": "技能CD -30%，射程 +50",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'skill_cooldown_max', player.skill_cooldown_max * 0.7),
            setattr(player, 'range_bonus', player.range_bonus + 50),
        ),
    },
    {
        "name": "法力屏障",
        "description": "受伤 -20%，HP恢复 +2/s",
        "category": "player",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_taken_mult', player.damage_taken_mult * 0.8),
            setattr(player, 'hp_regen', player.hp_regen + 2),
        ),
    },
    {
        "name": "奥术风暴",
        "description": "伤害 +12，攻速 +1.2/s，射程 +80",
        "category": "weapon",
        "rarity": "epic",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_bonus', player.damage_bonus + 12),
            setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 1.2),
            setattr(player, 'range_bonus', player.range_bonus + 80),
        ),
    },
    {
        "name": "湮灭之力",
        "description": "伤害 +20，暴击率 +12%，大招充能 +50%",
        "category": "weapon",
        "rarity": "legendary",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_bonus', player.damage_bonus + 20),
            setattr(player, 'crit_chance', player.crit_chance + 0.12),
            setattr(player, 'ultimate_regen_rate', player.ultimate_regen_rate * 1.5),
        ),
    },
]

# 弓手专属
ARCHER_UPGRADES = [
    {
        "name": "锋锐箭头",
        "description": "箭矢伤害 +5",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'damage_bonus', player.damage_bonus + 5),
    },
    {
        "name": "连射",
        "description": "攻速 +1.5/s",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 1.5),
    },
    {
        "name": "远射",
        "description": "射程 +100",
        "category": "weapon",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'range_bonus', player.range_bonus + 100),
    },
    {
        "name": "致命一击",
        "description": "暴击率 +10%",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: setattr(player, 'crit_chance', player.crit_chance + 0.1),
    },
    {
        "name": "疾风步",
        "description": "移速 +50",
        "category": "player",
        "rarity": "common",
        "apply": lambda player, weapon: setattr(player, 'speed_bonus', player.speed_bonus + 50),
    },
    {
        "name": "猎人本能",
        "description": "拾取范围 +80，移速 +25",
        "category": "player",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'attract_bonus', player.attract_bonus + 80),
            setattr(player, 'speed_bonus', player.speed_bonus + 25),
        ),
    },
    {
        "name": "鹰眼",
        "description": "暴击率 +8%，暴击伤害 +40%",
        "category": "weapon",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'crit_chance', player.crit_chance + 0.08),
            setattr(player, 'crit_damage', player.crit_damage + 0.4),
        ),
    },
    {
        "name": "灵巧翻滚",
        "description": "技能CD -30%，移速 +30",
        "category": "player",
        "rarity": "rare",
        "apply": lambda player, weapon: (
            setattr(player, 'skill_cooldown_max', player.skill_cooldown_max * 0.7),
            setattr(player, 'speed_bonus', player.speed_bonus + 30),
        ),
    },
    {
        "name": "穿透弹幕",
        "description": "攻速 +3/s，射程 +80",
        "category": "weapon",
        "rarity": "epic",
        "apply": lambda player, weapon: (
            setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 3.0),
            setattr(player, 'range_bonus', player.range_bonus + 80),
        ),
    },
    {
        "name": "万箭齐发",
        "description": "伤害 +12，攻速 +4/s，暴击率 +20%",
        "category": "weapon",
        "rarity": "legendary",
        "apply": lambda player, weapon: (
            setattr(player, 'damage_bonus', player.damage_bonus + 12),
            setattr(player, 'attack_rate_bonus', player.attack_rate_bonus + 4.0),
            setattr(player, 'crit_chance', player.crit_chance + 0.2),
        ),
    },
]

CHARACTER_UPGRADES = {
    "warrior": WARRIOR_UPGRADES,
    "mage": MAGE_UPGRADES,
    "archer": ARCHER_UPGRADES,
}


class UpgradeSystem:
    def __init__(self, character_type):
        self.character_type = character_type
        self.choosing = False
        self.choices = []
        self.pending_levels = 0

    def queue_levels(self, count):
        self.pending_levels += count
        if not self.choosing and self.pending_levels > 0:
            self._show_next_choice()

    def _show_next_choice(self):
        self.choosing = True
        self.pending_levels -= 1
        pool = COMMON_UPGRADES + CHARACTER_UPGRADES.get(self.character_type, [])
        self.choices = self._weighted_random_pick(pool, 3)

    def _weighted_random_pick(self, pool, count):
        weights = {
            "common": 50,
            "rare": 30,
            "epic": 15,
            "legendary": 5,
        }

        weighted_pool = []
        for item in pool:
            w = weights.get(item.get("rarity", "common"), 50)
            weighted_pool.append((item, w))

        selected = []
        remaining = list(weighted_pool)
        for _ in range(min(count, len(remaining))):
            total = sum(w for _, w in remaining)
            if total <= 0:
                break
            r = random.uniform(0, total)
            cumulative = 0
            for i, (item, w) in enumerate(remaining):
                cumulative += w
                if cumulative >= r:
                    selected.append(item)
                    remaining.pop(i)
                    break

        return selected

    def select(self, index, player, weapon):
        if 0 <= index < len(self.choices):
            self.choices[index]["apply"](player, weapon)
            self.choosing = False
            self.choices = []
            if self.pending_levels > 0:
                self._show_next_choice()
            return True
        return False


class ShopSystem:
    """铁铺商店系统 - 重做版"""
    def __init__(self):
        self.active = False
        self.items = []
        self.purchase_counts = {}
        self.refresh_cost = SHOP_REFRESH_BASE_COST
        self.refresh_count = 0

    def open_shop(self):
        self.active = True
        self.refresh_count = 0
        self.refresh_cost = SHOP_REFRESH_BASE_COST
        self._generate_items()

    def _generate_items(self):
        available = []
        for item in SHOP_ITEMS_POOL:
            bought = self.purchase_counts.get(item["id"], 0)
            remaining = item["max_quantity"] - bought
            if remaining > 0:
                available.append((item, remaining))

        rarity_weights = {"common": 50, "rare": 30, "epic": 15}
        weighted = []
        for item, remaining in available:
            w = rarity_weights.get(item.get("rarity", "common"), 50)
            weighted.append((item, remaining, w))

        self.items = []
        remaining_pool = list(weighted)
        for _ in range(min(SHOP_ITEMS_SHOWN, len(remaining_pool))):
            total = sum(w for _, _, w in remaining_pool)
            if total <= 0:
                break
            r = random.uniform(0, total)
            cumulative = 0
            for idx, (item, rem, w) in enumerate(remaining_pool):
                cumulative += w
                if cumulative >= r:
                    self.items.append({"data": item, "remaining": rem, "sold": False})
                    remaining_pool.pop(idx)
                    break

    def refresh(self, player):
        if player.coins < self.refresh_cost:
            return False
        player.coins -= self.refresh_cost
        self.refresh_count += 1
        self.refresh_cost = SHOP_REFRESH_BASE_COST + self.refresh_count * 4
        self._generate_items()
        return True

    def buy(self, index, player):
        if index < 0 or index >= len(self.items):
            return False
        slot = self.items[index]
        if slot["sold"]:
            return False
        item = slot["data"]
        if player.coins < item["cost"]:
            return False

        player.coins -= item["cost"]
        item_id = item["id"]

        apply_fn = SHOP_ITEM_EFFECTS.get(item_id)
        if apply_fn:
            apply_fn(player)

        self.purchase_counts[item_id] = self.purchase_counts.get(item_id, 0) + 1
        player.purchased_items.append(item_id)
        slot["sold"] = True
        slot["remaining"] -= 1
        return True

    def close_shop(self):
        self.active = False
        self.items = []
