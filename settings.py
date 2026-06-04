import pygame

# 屏幕设置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "吸血鬼幸存者 - 铁铺觉醒"

# 颜色
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 220)
YELLOW = (255, 220, 0)
PURPLE = (160, 50, 200)
ORANGE = (255, 140, 0)
GRAY = (100, 100, 100)
DARK_GRAY = (40, 40, 40)
LIGHT_BLUE = (100, 180, 255)
DARK_RED = (150, 20, 20)
GOLD = (255, 200, 50)
CYAN = (0, 220, 220)
PINK = (255, 100, 150)
DARK_PURPLE = (80, 0, 120)
LIME = (150, 255, 0)
ICE_BLUE = (150, 220, 255)
DARK_GREEN = (0, 100, 0)

# 瓷砖和地牢设置
TILE_SIZE = 32

# 瓷砖类型
TILE_FLOOR = 0
TILE_WALL = 1
TILE_DOOR = 2
TILE_DOOR_LOCKED = 3
TILE_STAIRS = 4
TILE_VOID = 5

# BSP地牢生成参数
DUNGEON_WIDTH = 100
DUNGEON_HEIGHT = 80
BSP_MIN_LEAF = 14
BSP_MAX_DEPTH = 5
MIN_ROOM_SIZE = 10
MAX_ROOM_SIZE = 20
CORRIDOR_WIDTH = 3
MIN_ROOMS = 8
MAX_ROOMS = 15

# 玩家基础设置
PLAYER_INVINCIBLE_TIME = 0.5
PLAYER_KNOCKBACK_FORCE = 300

# 角色配置
CHARACTER_CONFIGS = {
    "warrior": {
        "name": "战士",
        "description": "近战猛攻，高生命高护甲",
        "hp": 160,
        "speed": 210,
        "radius": 18,
        "color": RED,
        "attack_type": "melee",
        "attack_damage": 28,
        "attack_rate": 2.2,
        "attack_range": 85,
        "skill_name": "盾击",
        "skill_desc": "向前冲刺并击退范围内敌人",
        "skill_cooldown": 3.0,
        "skill_damage": 20,
        "skill_range": 80,
        "ultimate_name": "旋风斩",
        "ultimate_desc": "360度巨大旋风，对周围敌人造成大量伤害并击退",
        "ultimate_cooldown": 18.0,
        "ultimate_damage": 90,
        "ultimate_range": 220,
    },
    "mage": {
        "name": "法师",
        "description": "中距离法术，范围伤害",
        "hp": 85,
        "speed": 175,
        "radius": 14,
        "color": PURPLE,
        "attack_type": "magic",
        "attack_damage": 20,
        "attack_rate": 2.5,
        "attack_range": 320,
        "skill_name": "冰霜新星",
        "skill_desc": "释放冰环，冻结周围敌人并造成伤害",
        "skill_cooldown": 4.5,
        "skill_damage": 30,
        "skill_range": 130,
        "ultimate_name": "陨石术",
        "ultimate_desc": "召唤陨石群轰炸大范围区域",
        "ultimate_cooldown": 20.0,
        "ultimate_damage": 70,
        "ultimate_range": 380,
    },
    "archer": {
        "name": "弓手",
        "description": "远程精准，高射速高射程",
        "hp": 95,
        "speed": 200,
        "radius": 15,
        "color": GREEN,
        "attack_type": "ranged",
        "attack_damage": 14,
        "attack_rate": 5.0,
        "attack_range": 550,
        "skill_name": "闪避翻滚",
        "skill_desc": "快速翻滚闪避，短暂无敌并提高攻速",
        "skill_cooldown": 2.5,
        "skill_damage": 0,
        "skill_range": 120,
        "ultimate_name": "箭雨",
        "ultimate_desc": "向鼠标方向发射大量穿透箭矢",
        "ultimate_cooldown": 16.0,
        "ultimate_damage": 22,
        "ultimate_range": 700,
    },
}

# 经验设置
EXP_RADIUS = 8
EXP_ATTRACT_RANGE = 100
EXP_FLY_SPEED = 400
BASE_EXP_TO_LEVEL = 80
EXP_GROWTH_RATE = 1.18

# 波次设置
WAVE_DURATION = 30
MAX_ENEMIES = 60
BASE_SPAWN_RATE = 1.5
MIN_SPAWN_RATE = 0.25

# 难度配置
DIFFICULTY_CONFIGS = {
    "easy": {
        "name": "简单",
        "description": "适合新手，敌人减少",
        "enemy_hp_mult": 0.7,
        "enemy_damage_mult": 0.6,
        "spawn_rate_mult": 0.6,
        "max_enemies_mult": 0.6,
        "elite_chance_mult": 0.3,
        "exp_mult": 1.0,
        "player_damage_taken_mult": 0.7,
        "coin_mult": 1.2,
    },
    "normal": {
        "name": "普通",
        "description": "标准挑战体验",
        "enemy_hp_mult": 1.0,
        "enemy_damage_mult": 1.0,
        "spawn_rate_mult": 1.0,
        "max_enemies_mult": 1.0,
        "elite_chance_mult": 1.0,
        "exp_mult": 1.0,
        "player_damage_taken_mult": 1.0,
        "coin_mult": 1.0,
    },
    "hard": {
        "name": "困难",
        "description": "高风险高回报",
        "enemy_hp_mult": 1.6,
        "enemy_damage_mult": 1.5,
        "spawn_rate_mult": 1.4,
        "max_enemies_mult": 1.5,
        "elite_chance_mult": 2.0,
        "exp_mult": 1.3,
        "player_damage_taken_mult": 1.3,
        "coin_mult": 1.5,
    },
}

# 敌人设置（基础 + 新增类型）
ENEMY_TYPES = {
    "zombie": {
        "hp": 30,
        "damage": 10,
        "speed": 80,
        "radius": 14,
        "exp": 10,
        "color": GREEN,
        "coin_drop": 1,
        "ai": "chase",
    },
    "bat": {
        "hp": 15,
        "damage": 5,
        "speed": 140,
        "radius": 10,
        "exp": 7,
        "color": PURPLE,
        "coin_drop": 1,
        "ai": "swoop",
    },
    "skeleton": {
        "hp": 40,
        "damage": 8,
        "speed": 90,
        "radius": 13,
        "exp": 12,
        "color": WHITE,
        "coin_drop": 2,
        "ai": "chase",
    },
    "ghost": {
        "hp": 25,
        "damage": 7,
        "speed": 110,
        "radius": 12,
        "exp": 12,
        "color": ICE_BLUE,
        "coin_drop": 2,
        "ai": "orbit",
    },
    "slime": {
        "hp": 50,
        "damage": 6,
        "speed": 60,
        "radius": 16,
        "exp": 8,
        "color": LIME,
        "coin_drop": 1,
        "ai": "split",
        "split_count": 2,
    },
    "necromancer": {
        "hp": 45,
        "damage": 12,
        "speed": 55,
        "radius": 14,
        "exp": 25,
        "color": DARK_PURPLE,
        "coin_drop": 3,
        "ai": "ranged",
        "attack_range": 250,
        "attack_cooldown": 2.5,
    },
    "elite_zombie": {
        "hp": 120,
        "damage": 22,
        "speed": 65,
        "radius": 20,
        "exp": 40,
        "color": DARK_RED,
        "coin_drop": 5,
        "ai": "charge",
    },
    "elite_bat": {
        "hp": 60,
        "damage": 14,
        "speed": 170,
        "radius": 14,
        "exp": 30,
        "color": ORANGE,
        "coin_drop": 4,
        "ai": "swoop",
    },
    "elite_ghost": {
        "hp": 80,
        "damage": 18,
        "speed": 130,
        "radius": 16,
        "exp": 45,
        "color": (180, 220, 255),
        "coin_drop": 6,
        "ai": "orbit",
    },
    "boss_golem": {
        "hp": 600,
        "damage": 35,
        "speed": 45,
        "radius": 34,
        "exp": 200,
        "color": DARK_GRAY,
        "coin_drop": 20,
        "ai": "boss_slam",
    },
    "boss_vampire": {
        "hp": 400,
        "damage": 28,
        "speed": 110,
        "radius": 26,
        "exp": 180,
        "color": (80, 0, 80),
        "coin_drop": 18,
        "ai": "boss_teleport",
    },
    "boss_dragon": {
        "hp": 800,
        "damage": 40,
        "speed": 60,
        "radius": 38,
        "exp": 300,
        "color": (200, 50, 0),
        "coin_drop": 30,
        "ai": "boss_breath",
    },
}

# 铁铺/商店物品池
SHOP_REFRESH_BASE_COST = 8
SHOP_ITEMS_SHOWN = 4

SHOP_ITEMS_POOL = [
    {
        "id": "sharp_stone",
        "name": "锋利磨石",
        "description": "伤害 +5",
        "stat_preview": "+5 伤害",
        "cost": 12,
        "max_quantity": 99,
        "icon_color": RED,
        "rarity": "common",
    },
    {
        "id": "light_armor",
        "name": "轻甲碎片",
        "description": "护甲 +3",
        "stat_preview": "+3 护甲",
        "cost": 10,
        "max_quantity": 99,
        "icon_color": GRAY,
        "rarity": "common",
    },
    {
        "id": "wind_boots",
        "name": "疾风靴",
        "description": "移速 +25",
        "stat_preview": "+25 移速",
        "cost": 8,
        "max_quantity": 99,
        "icon_color": CYAN,
        "rarity": "common",
    },
    {
        "id": "life_crystal",
        "name": "生命水晶",
        "description": "最大HP +40 并恢复满",
        "stat_preview": "+40 生命",
        "cost": 15,
        "max_quantity": 99,
        "icon_color": GREEN,
        "rarity": "common",
    },
    {
        "id": "vampire_fang",
        "name": "吸血之牙",
        "description": "攻击吸血 +3%",
        "stat_preview": "+3% 吸血",
        "cost": 20,
        "max_quantity": 5,
        "icon_color": DARK_RED,
        "rarity": "rare",
    },
    {
        "id": "precision_lens",
        "name": "精准透镜",
        "description": "暴击率 +8%",
        "stat_preview": "+8% 暴击",
        "cost": 18,
        "max_quantity": 5,
        "icon_color": ORANGE,
        "rarity": "rare",
    },
    {
        "id": "magnet_gem",
        "name": "磁力宝石",
        "description": "拾取范围 +60",
        "stat_preview": "+60 拾取",
        "cost": 6,
        "max_quantity": 99,
        "icon_color": LIGHT_BLUE,
        "rarity": "common",
    },
    {
        "id": "ult_essence",
        "name": "大招精华",
        "description": "大招充能速度 +30%",
        "stat_preview": "+30% 充能",
        "cost": 22,
        "max_quantity": 3,
        "icon_color": GOLD,
        "rarity": "rare",
    },
    {
        "id": "attack_speed_potion",
        "name": "狂怒药剂",
        "description": "攻速 +1.0/s",
        "stat_preview": "+1.0 攻速",
        "cost": 14,
        "max_quantity": 99,
        "icon_color": YELLOW,
        "rarity": "common",
    },
    {
        "id": "thorns_shield",
        "name": "荆棘护盾",
        "description": "被动：受击反弹15点伤害",
        "stat_preview": "反伤 15",
        "cost": 25,
        "max_quantity": 1,
        "icon_color": LIME,
        "rarity": "epic",
    },
    {
        "id": "revival_mark",
        "name": "复活之印",
        "description": "被动：死亡时复活一次(30%HP)",
        "stat_preview": "复活 x1",
        "cost": 35,
        "max_quantity": 1,
        "icon_color": GOLD,
        "rarity": "epic",
    },
    {
        "id": "crit_explosion",
        "name": "暴击引爆",
        "description": "被动：暴击时产生小范围爆炸",
        "stat_preview": "暴击AoE",
        "cost": 28,
        "max_quantity": 1,
        "icon_color": ORANGE,
        "rarity": "epic",
    },
    {
        "id": "damage_range",
        "name": "远征弓弦",
        "description": "射程 +80",
        "stat_preview": "+80 射程",
        "cost": 12,
        "max_quantity": 99,
        "icon_color": GREEN,
        "rarity": "common",
    },
    {
        "id": "heavy_armor",
        "name": "重甲板",
        "description": "护甲 +8, 移速 -15",
        "stat_preview": "+8护甲 -15速",
        "cost": 16,
        "max_quantity": 3,
        "icon_color": DARK_GRAY,
        "rarity": "rare",
    },
    {
        "id": "skill_cooldown",
        "name": "时光碎片",
        "description": "技能冷却 -20%",
        "stat_preview": "-20% 技能CD",
        "cost": 20,
        "max_quantity": 3,
        "icon_color": CYAN,
        "rarity": "rare",
    },
]

SHOP_ITEM_EFFECTS = {
    "sharp_stone": lambda p: setattr(p, 'damage_bonus', p.damage_bonus + 5),
    "light_armor": lambda p: setattr(p, 'armor', p.armor + 3),
    "wind_boots": lambda p: setattr(p, 'speed_bonus', p.speed_bonus + 25),
    "life_crystal": lambda p: (setattr(p, 'max_hp', p.max_hp + 40), setattr(p, 'hp', p.max_hp)),
    "vampire_fang": lambda p: setattr(p, 'lifesteal', p.lifesteal + 0.03),
    "precision_lens": lambda p: setattr(p, 'crit_chance', p.crit_chance + 0.08),
    "magnet_gem": lambda p: setattr(p, 'attract_bonus', p.attract_bonus + 60),
    "ult_essence": lambda p: setattr(p, 'ultimate_regen_rate', p.ultimate_regen_rate * 1.3),
    "attack_speed_potion": lambda p: setattr(p, 'attack_rate_bonus', p.attack_rate_bonus + 1.0),
    "thorns_shield": lambda p: p.passives.append({"id": "thorns", "name": "荆棘护盾: 反伤15"}),
    "revival_mark": lambda p: p.passives.append({"id": "revival", "name": "复活之印: 死亡复活一次"}),
    "crit_explosion": lambda p: p.passives.append({"id": "crit_explosion", "name": "暴击引爆: 暴击AoE"}),
    "damage_range": lambda p: setattr(p, 'range_bonus', p.range_bonus + 80),
    "heavy_armor": lambda p: (setattr(p, 'armor', p.armor + 8), setattr(p, 'speed_bonus', p.speed_bonus - 15)),
    "skill_cooldown": lambda p: setattr(p, 'skill_cooldown_max', p.skill_cooldown_max * 0.8),
}
