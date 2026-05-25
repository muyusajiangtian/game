# 游戏配置常量
import pygame

# 屏幕设置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "吸血鬼幸存者"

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

# 玩家设置
PLAYER_HP = 100
PLAYER_SPEED = 200
PLAYER_RADIUS = 16
PLAYER_INVINCIBLE_TIME = 0.5
PLAYER_KNOCKBACK_FORCE = 300

# 武器设置
WEAPON_DAMAGE = 10
WEAPON_FIRE_RATE = 3  # 发/秒
WEAPON_RANGE = 500
BULLET_SPEED = 600
BULLET_RADIUS = 5
BULLET_MAX = 100

# 经验设置
EXP_RADIUS = 8
EXP_ATTRACT_RANGE = 100
EXP_FLY_SPEED = 400
BASE_EXP_TO_LEVEL = 100
EXP_GROWTH_RATE = 1.2  # 每级经验递增系数

# 波次设置
WAVE_DURATION = 30  # 秒
MAX_ENEMIES = 50
BASE_SPAWN_RATE = 1.5  # 初始生成间隔（秒）
MIN_SPAWN_RATE = 0.3

# 敌人设置
ENEMY_TYPES = {
    "zombie": {
        "hp": 30,
        "damage": 10,
        "speed": 80,
        "radius": 14,
        "exp": 10,
        "color": GREEN,
    },
    "bat": {
        "hp": 15,
        "damage": 5,
        "speed": 140,
        "radius": 10,
        "exp": 7,
        "color": PURPLE,
    },
    "elite_zombie": {
        "hp": 100,
        "damage": 20,
        "speed": 60,
        "radius": 20,
        "exp": 40,
        "color": DARK_RED,
    },
    "elite_bat": {
        "hp": 50,
        "damage": 12,
        "speed": 160,
        "radius": 14,
        "exp": 30,
        "color": ORANGE,
    },
    "boss_golem": {
        "hp": 500,
        "damage": 30,
        "speed": 40,
        "radius": 32,
        "exp": 200,
        "color": DARK_GRAY,
    },
    "boss_vampire": {
        "hp": 350,
        "damage": 25,
        "speed": 100,
        "radius": 24,
        "exp": 150,
        "color": (80, 0, 80),
    },
}
