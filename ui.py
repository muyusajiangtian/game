import pygame
import math
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, CHARACTER_CONFIGS, DIFFICULTY_CONFIGS,
    WHITE, BLACK, RED, GREEN, YELLOW, GRAY, GOLD, DARK_GRAY, LIGHT_BLUE, CYAN, PURPLE, ORANGE
)
from upgrade import RARITY_COLORS, RARITY_NAMES


class UI:
    def __init__(self):
        pygame.font.init()
        font_name = "C:/Windows/Fonts/msyh.ttc"
        try:
            self.font = pygame.font.Font(font_name, 18)
            self.font_large = pygame.font.Font(font_name, 28)
            self.font_title = pygame.font.Font(font_name, 48)
            self.font_small = pygame.font.Font(font_name, 14)
            self.font_medium = pygame.font.Font(font_name, 22)
            self.font_huge = pygame.font.Font(font_name, 64)
        except FileNotFoundError:
            self.font = pygame.font.Font(None, 18)
            self.font_large = pygame.font.Font(None, 28)
            self.font_title = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 14)
            self.font_medium = pygame.font.Font(None, 22)
            self.font_huge = pygame.font.Font(None, 64)

        self.wave_announce_text = ""
        self.wave_announce_timer = 0

    def announce_wave(self, wave):
        self.wave_announce_text = f"第 {wave} 波"
        self.wave_announce_timer = 2.0

    def update(self, dt):
        if self.wave_announce_timer > 0:
            self.wave_announce_timer -= dt

    def draw_character_select(self, surface, selected_index):
        surface.fill((8, 8, 18))

        # 背景装饰
        for i in range(20):
            x = (i * 67) % SCREEN_WIDTH
            y = (i * 43) % SCREEN_HEIGHT
            r = 30 + (i * 17) % 50
            pygame.draw.circle(surface, (15, 15, 30), (x, y), r)

        title = self.font_title.render("选择角色", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 55))
        surface.blit(title, title_rect)

        subtitle = self.font_small.render("每位英雄拥有独特技能和大招", True, GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 90))
        surface.blit(subtitle, subtitle_rect)

        characters = list(CHARACTER_CONFIGS.keys())
        card_width = 320
        card_height = 420
        total_width = len(characters) * card_width + (len(characters) - 1) * 30
        start_x = (SCREEN_WIDTH - total_width) // 2

        for i, char_key in enumerate(characters):
            config = CHARACTER_CONFIGS[char_key]
            x = start_x + i * (card_width + 30)
            y = 110
            rect = pygame.Rect(x, y, card_width, card_height)

            if i == selected_index:
                # 选中高亮
                pygame.draw.rect(surface, (35, 35, 55), rect, border_radius=8)
                pygame.draw.rect(surface, GOLD, rect, 3, border_radius=8)
                # 光晕效果
                glow_rect = rect.inflate(6, 6)
                pygame.draw.rect(surface, (80, 60, 0), glow_rect, 1, border_radius=10)
            else:
                pygame.draw.rect(surface, (20, 20, 35), rect, border_radius=8)
                pygame.draw.rect(surface, (60, 60, 80), rect, 2, border_radius=8)

            # 角色图标 - 更精细
            icon_y = y + 55
            icon_x = x + card_width // 2
            # 外圈
            pygame.draw.circle(surface, config["color"], (icon_x, icon_y), 32)
            pygame.draw.circle(surface, WHITE, (icon_x, icon_y), 32, 2)
            # 内圈装饰
            pygame.draw.circle(surface, (255, 255, 255, 80), (icon_x, icon_y), 22, 1)
            # 类型图标
            if char_key == "warrior":
                pygame.draw.line(surface, WHITE, (icon_x - 8, icon_y + 8), (icon_x + 8, icon_y - 8), 3)
                pygame.draw.line(surface, WHITE, (icon_x - 4, icon_y - 4), (icon_x + 4, icon_y + 4), 2)
            elif char_key == "mage":
                for angle in range(0, 360, 72):
                    rad = math.radians(angle)
                    px = icon_x + int(math.cos(rad) * 12)
                    py = icon_y + int(math.sin(rad) * 12)
                    pygame.draw.circle(surface, CYAN, (px, py), 3)
                pygame.draw.circle(surface, (200, 100, 255), (icon_x, icon_y), 6)
            elif char_key == "archer":
                pygame.draw.arc(surface, WHITE, (icon_x - 10, icon_y - 14, 20, 28), -1.0, 1.0, 2)
                pygame.draw.line(surface, YELLOW, (icon_x + 4, icon_y), (icon_x + 14, icon_y), 2)

            # 名称
            name = self.font_large.render(config["name"], True, WHITE)
            name_rect = name.get_rect(center=(icon_x, icon_y + 55))
            surface.blit(name, name_rect)

            # 描述
            desc = self.font_small.render(config["description"], True, GRAY)
            desc_rect = desc.get_rect(center=(icon_x, icon_y + 80))
            surface.blit(desc, desc_rect)

            # 属性
            stats_y = icon_y + 105
            stats = [
                ("生命", str(config['hp']), GREEN),
                ("移速", str(config['speed']), CYAN),
                ("攻击", str(config['attack_damage']), RED),
                ("攻速", f"{config['attack_rate']}/s", ORANGE),
                ("范围", str(config['attack_range']), LIGHT_BLUE),
                ("类型", {"melee": "近战", "magic": "法术", "ranged": "远程"}[config["attack_type"]], YELLOW),
            ]
            for j, (label, value, color) in enumerate(stats):
                label_text = self.font_small.render(f"{label}:", True, GRAY)
                surface.blit(label_text, (x + 30, stats_y + j * 24))
                val_text = self.font_small.render(value, True, color)
                surface.blit(val_text, (x + 80, stats_y + j * 24))

            # 大招信息
            ult_y = stats_y + len(stats) * 24 + 10
            pygame.draw.line(surface, (50, 50, 70), (x + 20, ult_y - 5), (x + card_width - 20, ult_y - 5))
            ult_name = self.font.render(f"★ {config['ultimate_name']}", True, CYAN)
            surface.blit(ult_name, (x + 30, ult_y))
            ult_desc = self.font_small.render(config["ultimate_desc"], True, GRAY)
            surface.blit(ult_desc, (x + 30, ult_y + 25))
            cd_text = self.font_small.render(f"冷却: {config['ultimate_cooldown']}秒 | 伤害: {config['ultimate_damage']}", True, YELLOW)
            surface.blit(cd_text, (x + 30, ult_y + 48))

        # 操作提示
        hint = self.font.render("◀ A/D 切换角色 ▶ | Enter 确认", True, YELLOW)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
        surface.blit(hint, hint_rect)

    def draw_difficulty_select(self, surface, selected_index):
        surface.fill((8, 8, 18))

        title = self.font_title.render("选择难度", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 70))
        surface.blit(title, title_rect)

        difficulties = list(DIFFICULTY_CONFIGS.keys())
        card_width = 320
        card_height = 380
        total_width = len(difficulties) * card_width + (len(difficulties) - 1) * 40
        start_x = (SCREEN_WIDTH - total_width) // 2

        diff_colors = [GREEN, YELLOW, RED]

        for i, diff_key in enumerate(difficulties):
            config = DIFFICULTY_CONFIGS[diff_key]
            x = start_x + i * (card_width + 40)
            y = 130
            rect = pygame.Rect(x, y, card_width, card_height)

            if i == selected_index:
                pygame.draw.rect(surface, (35, 35, 55), rect, border_radius=8)
                pygame.draw.rect(surface, diff_colors[i], rect, 3, border_radius=8)
            else:
                pygame.draw.rect(surface, (20, 20, 35), rect, border_radius=8)
                pygame.draw.rect(surface, (60, 60, 80), rect, 2, border_radius=8)

            # 难度名称
            name = self.font_large.render(config["name"], True, diff_colors[i])
            name_rect = name.get_rect(center=(x + card_width // 2, y + 40))
            surface.blit(name, name_rect)

            # 描述
            desc = self.font.render(config["description"], True, WHITE)
            desc_rect = desc.get_rect(center=(x + card_width // 2, y + 72))
            surface.blit(desc, desc_rect)

            # 分割线
            pygame.draw.line(surface, (50, 50, 70), (x + 20, y + 92), (x + card_width - 20, y + 92))

            # 详细参数
            details_y = y + 105
            details = [
                (f"敌人生命: x{config['enemy_hp_mult']}", config['enemy_hp_mult']),
                (f"敌人伤害: x{config['enemy_damage_mult']}", config['enemy_damage_mult']),
                (f"出怪速度: x{config['spawn_rate_mult']}", config['spawn_rate_mult']),
                (f"怪物上限: x{config['max_enemies_mult']}", config['max_enemies_mult']),
                (f"精英概率: x{config['elite_chance_mult']}", config['elite_chance_mult']),
                (f"经验奖励: x{config['exp_mult']}", config['exp_mult']),
                (f"受伤倍率: x{config['player_damage_taken_mult']}", config['player_damage_taken_mult']),
                (f"金币加成: x{config['coin_mult']}", config['coin_mult']),
            ]
            for j, (detail, val) in enumerate(details):
                if val < 1.0:
                    color = GREEN
                elif val > 1.0:
                    color = ORANGE if val <= 1.5 else RED
                else:
                    color = WHITE
                detail_text = self.font_small.render(detail, True, color)
                surface.blit(detail_text, (x + 30, details_y + j * 27))

        hint = self.font.render("◀ A/D 切换难度 ▶ | Enter 确认 | ESC 返回", True, YELLOW)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
        surface.blit(hint, hint_rect)

    def draw_hud(self, surface, player, weapon, wave_manager, ultimate_system):
        # 血条
        bar_x, bar_y = 20, 20
        bar_width, bar_height = 220, 22
        hp_ratio = player.hp / player.max_hp
        # 血条背景
        pygame.draw.rect(surface, (30, 0, 0), (bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2), border_radius=3)
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height), border_radius=3)
        hp_color = RED if hp_ratio < 0.3 else ORANGE if hp_ratio < 0.6 else (50, 200, 50)
        if hp_ratio > 0:
            pygame.draw.rect(surface, hp_color, (bar_x, bar_y, int(bar_width * hp_ratio), bar_height), border_radius=3)
        pygame.draw.rect(surface, (150, 150, 150), (bar_x, bar_y, bar_width, bar_height), 1, border_radius=3)
        hp_text = self.font_small.render(f"♥ {int(player.hp)}/{player.max_hp}", True, WHITE)
        surface.blit(hp_text, (bar_x + 5, bar_y + 3))

        # 经验条
        exp_y = bar_y + bar_height + 5
        exp_ratio = player.exp / player.exp_to_level
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, exp_y, bar_width, 14), border_radius=2)
        if exp_ratio > 0:
            pygame.draw.rect(surface, LIGHT_BLUE, (bar_x, exp_y, int(bar_width * exp_ratio), 14), border_radius=2)
        pygame.draw.rect(surface, (100, 100, 120), (bar_x, exp_y, bar_width, 14), 1, border_radius=2)
        exp_text = self.font_small.render(f"EXP: {player.exp}/{player.exp_to_level}", True, WHITE)
        surface.blit(exp_text, (bar_x + 5, exp_y))

        # 大招能量条
        ult_y = exp_y + 19
        ult_progress = player.get_ultimate_progress()
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, ult_y, bar_width, 16), border_radius=2)
        ult_color = CYAN if player.ultimate_ready else (0, 80, 100)
        if ult_progress > 0:
            pygame.draw.rect(surface, ult_color, (bar_x, ult_y, int(bar_width * ult_progress), 16), border_radius=2)
        pygame.draw.rect(surface, (100, 100, 120), (bar_x, ult_y, bar_width, 16), 1, border_radius=2)
        config = CHARACTER_CONFIGS[player.character_type]
        ult_status = "★就绪!" if player.ultimate_ready else f"{ult_progress * 100:.0f}%"
        ult_text = self.font_small.render(
            f"{config['ultimate_name']} [空格] {ult_status}", True, WHITE
        )
        surface.blit(ult_text, (bar_x + 5, ult_y + 1))

        # 技能冷却条
        skill_y = ult_y + 20
        skill_progress = player.get_skill_progress()
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, skill_y, bar_width, 14), border_radius=2)
        skill_color = ORANGE if player.skill_ready else (80, 50, 0)
        if skill_progress > 0:
            pygame.draw.rect(surface, skill_color, (bar_x, skill_y, int(bar_width * skill_progress), 14), border_radius=2)
        pygame.draw.rect(surface, (100, 100, 120), (bar_x, skill_y, bar_width, 14), 1, border_radius=2)
        skill_status = "就绪" if player.skill_ready else f"{skill_progress * 100:.0f}%"
        skill_text = self.font_small.render(
            f"{config['skill_name']} [E] {skill_status}", True, WHITE
        )
        surface.blit(skill_text, (bar_x + 5, skill_y))

        # 等级和金币
        info_x = bar_x + bar_width + 15
        level_text = self.font.render(f"Lv.{player.level}", True, GOLD)
        surface.blit(level_text, (info_x, bar_y))
        coin_text = self.font_small.render(f"金币: {player.coins}", True, GOLD)
        surface.blit(coin_text, (info_x, bar_y + 25))
        char_name = self.font_small.render(
            f"{config['name']} | 击杀: {player.kills}", True, config["color"]
        )
        surface.blit(char_name, (info_x, bar_y + 44))

        # 波次信息（右上角）
        wave_x = SCREEN_WIDTH - 160
        wave_text = self.font.render(f"第 {wave_manager.wave} 波", True, WHITE)
        surface.blit(wave_text, (wave_x, 20))
        time_min = int(wave_manager.total_time) // 60
        time_sec = int(wave_manager.total_time) % 60
        time_text = self.font_small.render(f"时间: {time_min:02d}:{time_sec:02d}", True, GRAY)
        surface.blit(time_text, (wave_x, 45))
        # 波次进度条
        wave_progress = wave_manager.wave_timer / 30.0
        pygame.draw.rect(surface, DARK_GRAY, (wave_x, 65, 130, 6), border_radius=2)
        pygame.draw.rect(surface, (100, 100, 200), (wave_x, 65, int(130 * wave_progress), 6), border_radius=2)

        # 底部属性
        info_y = SCREEN_HEIGHT - 55
        attack_info = [
            f"伤害:{player.get_attack_damage()}",
            f"攻速:{player.get_attack_rate():.1f}/s",
            f"范围:{player.get_attack_range()}",
        ]
        player_info = [
            f"移速:{player.speed + player.speed_bonus}",
            f"护甲:{player.armor}",
            f"暴击:{int(player.crit_chance * 100)}%",
        ]
        for i, text in enumerate(attack_info):
            rendered = self.font_small.render(text, True, (180, 180, 200))
            surface.blit(rendered, (20 + i * 100, info_y))
        for i, text in enumerate(player_info):
            rendered = self.font_small.render(text, True, (180, 180, 200))
            surface.blit(rendered, (20 + i * 100, info_y + 18))

        # 波次公告
        if self.wave_announce_timer > 0:
            alpha = min(1.0, self.wave_announce_timer)
            announce = self.font_large.render(self.wave_announce_text, True, GOLD)
            rect = announce.get_rect(center=(SCREEN_WIDTH // 2, 120))
            surface.blit(announce, rect)

        # 操作提示
        controls = self.font_small.render("WASD移动 | E技能 | 空格大招 | C属性 | ESC暂停", True, (80, 80, 100))
        surface.blit(controls, (SCREEN_WIDTH // 2 - 140, SCREEN_HEIGHT - 18))

    def draw_upgrade_menu(self, surface, choices):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(170)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        title = self.font_large.render("⬆ 选择升级 ⬆", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 130))
        surface.blit(title, title_rect)

        hint = self.font_small.render("点击卡片 或 按数字键 1/2/3 选择", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, 160))
        surface.blit(hint, hint_rect)

        mouse_pos = pygame.mouse.get_pos()

        card_width = 350
        card_height = 90
        total_height = len(choices) * (card_height + 15)
        start_y = (SCREEN_HEIGHT - total_height) // 2

        for i, choice in enumerate(choices):
            x = SCREEN_WIDTH // 2 - card_width // 2
            y = start_y + i * (card_height + 15)
            rect = pygame.Rect(x, y, card_width, card_height)

            rarity = choice.get("rarity", "common")
            rarity_color = RARITY_COLORS.get(rarity, (200, 200, 200))

            if rect.collidepoint(mouse_pos):
                pygame.draw.rect(surface, (50, 50, 70), rect, border_radius=6)
                pygame.draw.rect(surface, rarity_color, rect, 2, border_radius=6)
            else:
                pygame.draw.rect(surface, (30, 30, 45), rect, border_radius=6)
                pygame.draw.rect(surface, rarity_color, rect, 2, border_radius=6)

            # 左侧稀有度标识
            pygame.draw.rect(surface, rarity_color, (x, y, 5, card_height), border_radius=2)

            # 编号
            num_text = self.font.render(f"[{i + 1}]", True, YELLOW)
            surface.blit(num_text, (x + 15, y + 12))

            # 名称 + 稀有度
            name_text = self.font.render(choice["name"], True, rarity_color)
            surface.blit(name_text, (x + 55, y + 12))

            rarity_label = RARITY_NAMES.get(rarity, "普通")
            rarity_text = self.font_small.render(f"[{rarity_label}]", True, rarity_color)
            surface.blit(rarity_text, (x + 55 + name_text.get_width() + 8, y + 15))

            # 描述
            desc_text = self.font_small.render(choice["description"], True, (180, 180, 200))
            surface.blit(desc_text, (x + 55, y + 42))

            # 类型标签
            cat = "武器" if choice["category"] == "weapon" else "角色"
            cat_color = LIGHT_BLUE if choice["category"] == "weapon" else GREEN
            cat_text = self.font_small.render(f"[{cat}]", True, cat_color)
            surface.blit(cat_text, (x + card_width - 50, y + 15))

    def draw_shop(self, surface, shop_system, player):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        title = self.font_large.render("⚒ 铁铺商店 ⚒", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 70))
        surface.blit(title, title_rect)

        coins_text = self.font.render(f"金币: {player.coins}", True, GOLD)
        coins_rect = coins_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        surface.blit(coins_text, coins_rect)

        card_width = 250
        num_items = len(shop_system.items)
        total_width = num_items * card_width + (num_items - 1) * 20
        start_x = (SCREEN_WIDTH - total_width) // 2

        rarity_colors = {"common": (200, 200, 200), "rare": (100, 150, 255), "epic": (200, 100, 255)}
        mouse_pos = pygame.mouse.get_pos()

        for i, slot in enumerate(shop_system.items):
            item = slot["data"]
            x = start_x + i * (card_width + 20)
            y = 140
            card_height = 300
            rect = pygame.Rect(x, y, card_width, card_height)

            is_sold = slot["sold"]
            can_afford = player.coins >= item["cost"] and not is_sold
            rarity_color = rarity_colors.get(item.get("rarity", "common"), (200, 200, 200))

            if is_sold:
                pygame.draw.rect(surface, (15, 15, 20), rect, border_radius=6)
                pygame.draw.rect(surface, (40, 40, 40), rect, 2, border_radius=6)
                sold_text = self.font_large.render("已售出", True, (60, 60, 60))
                sold_rect = sold_text.get_rect(center=rect.center)
                surface.blit(sold_text, sold_rect)
                continue

            if rect.collidepoint(mouse_pos) and can_afford:
                pygame.draw.rect(surface, (45, 45, 60), rect, border_radius=6)
                pygame.draw.rect(surface, rarity_color, rect, 2, border_radius=6)
            else:
                pygame.draw.rect(surface, (25, 25, 40), rect, border_radius=6)
                border = rarity_color if can_afford else (60, 60, 60)
                pygame.draw.rect(surface, border, rect, 2, border_radius=6)

            # 稀有度条
            pygame.draw.rect(surface, rarity_color, (x, y, 4, card_height), border_radius=2)

            # 编号
            num_text = self.font_small.render(f"[{i + 1}]", True, YELLOW)
            surface.blit(num_text, (x + 12, y + 10))

            # 属性预览 (大字)
            stat_text = self.font_large.render(item["stat_preview"], True, rarity_color)
            stat_rect = stat_text.get_rect(center=(x + card_width // 2, y + 70))
            surface.blit(stat_text, stat_rect)

            # 物品名
            name_text = self.font.render(item["name"], True, WHITE)
            name_rect = name_text.get_rect(center=(x + card_width // 2, y + 120))
            surface.blit(name_text, name_rect)

            # 描述
            desc_text = self.font_small.render(item["description"], True, GRAY)
            desc_rect = desc_text.get_rect(center=(x + card_width // 2, y + 150))
            surface.blit(desc_text, desc_rect)

            # 图标
            icon_color = item.get("icon_color", GRAY)
            pygame.draw.circle(surface, icon_color, (x + card_width // 2, y + 195), 18)
            pygame.draw.circle(surface, WHITE, (x + card_width // 2, y + 195), 18, 2)

            # 库存
            remaining = slot["remaining"]
            stock_text = self.font_small.render(f"库存: {remaining}", True, GRAY)
            stock_rect = stock_text.get_rect(center=(x + card_width // 2, y + 235))
            surface.blit(stock_text, stock_rect)

            # 价格
            cost_color = GOLD if can_afford else RED
            cost_text = self.font.render(f"{item['cost']} 金币", True, cost_color)
            cost_rect = cost_text.get_rect(center=(x + card_width // 2, y + 265))
            surface.blit(cost_text, cost_rect)

        # 底部刷新和操作提示
        refresh_y = 470
        refresh_text = self.font.render(f"R 刷新商品 ({shop_system.refresh_cost}金币)", True,
                                         GOLD if player.coins >= shop_system.refresh_cost else RED)
        refresh_rect = refresh_text.get_rect(center=(SCREEN_WIDTH // 2, refresh_y))
        surface.blit(refresh_text, refresh_rect)

        hint = self.font_small.render("1-4 购买 | R 刷新 | ESC 跳过", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, refresh_y + 30))
        surface.blit(hint, hint_rect)

    def get_upgrade_click(self, mouse_pos, num_choices):
        card_width = 350
        card_height = 90
        total_height = num_choices * (card_height + 15)
        start_y = (SCREEN_HEIGHT - total_height) // 2

        for i in range(num_choices):
            x = SCREEN_WIDTH // 2 - card_width // 2
            y = start_y + i * (card_height + 15)
            rect = pygame.Rect(x, y, card_width, card_height)
            if rect.collidepoint(mouse_pos):
                return i
        return None

    def get_shop_click(self, mouse_pos, num_items):
        card_width = 250
        total_width = num_items * card_width + (num_items - 1) * 20
        start_x = (SCREEN_WIDTH - total_width) // 2

        for i in range(num_items):
            x = start_x + i * (card_width + 20)
            y = 190
            card_height = 280
            rect = pygame.Rect(x, y, card_width, card_height)
            if rect.collidepoint(mouse_pos):
                return i
        return None

    def draw_game_over(self, surface, player, wave_manager):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(190)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        title = self.font_huge.render("GAME OVER", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 110))
        surface.blit(title, title_rect)

        config = CHARACTER_CONFIGS[player.character_type]
        char_text = self.font.render(f"角色: {config['name']}", True, config["color"])
        char_rect = char_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        surface.blit(char_text, char_rect)

        time_min = int(wave_manager.total_time) // 60
        time_sec = int(wave_manager.total_time) % 60
        stats = [
            f"存活时间: {time_min}分{time_sec}秒",
            f"达到等级: {player.level}",
            f"到达波次: {wave_manager.wave}",
            f"击杀数: {player.kills}",
            f"获得金币: {player.total_coins}",
        ]
        for i, text in enumerate(stats):
            color = WHITE if i < 3 else GOLD
            rendered = self.font.render(text, True, color)
            rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10 + i * 32))
            surface.blit(rendered, rect)

        restart = self.font.render("按 R 重新开始", True, YELLOW)
        restart_rect = restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 170))
        surface.blit(restart, restart_rect)

    def draw_pause_menu(self, surface, selected):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        title = self.font_title.render("暂停", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 140))
        surface.blit(title, title_rect)

        options = ["继续游戏", "保存退出", "重新开始", "返回主菜单"]
        for i, text in enumerate(options):
            y = SCREEN_HEIGHT // 2 - 50 + i * 55
            rect = pygame.Rect(SCREEN_WIDTH // 2 - 120, y - 15, 240, 45)

            if i == selected:
                pygame.draw.rect(surface, (50, 50, 70), rect, border_radius=6)
                pygame.draw.rect(surface, GOLD, rect, 2, border_radius=6)
                color = GOLD
            else:
                pygame.draw.rect(surface, (30, 30, 45), rect, border_radius=6)
                pygame.draw.rect(surface, GRAY, rect, 1, border_radius=6)
                color = WHITE

            rendered = self.font_large.render(text, True, color)
            text_rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, y + 7))
            surface.blit(rendered, text_rect)

        hint = self.font_small.render("W/S 选择 | Enter 确认 | ESC 继续", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 180))
        surface.blit(hint, hint_rect)

    def draw_main_menu(self, surface, selected, save_system):
        surface.fill((5, 5, 15))

        for i in range(30):
            x = (i * 53 + int(pygame.time.get_ticks() * 0.01)) % SCREEN_WIDTH
            y = (i * 37) % SCREEN_HEIGHT
            pygame.draw.circle(surface, (15, 15, 30), (x, y), 20 + i % 15)

        title = self.font_huge.render("铁铺觉醒", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        surface.blit(title, title_rect)

        subtitle = self.font.render("吸血鬼幸存者", True, GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 170))
        surface.blit(subtitle, subtitle_rect)

        version = self.font_small.render("v0.1", True, (80, 80, 100))
        surface.blit(version, (SCREEN_WIDTH - 50, SCREEN_HEIGHT - 25))

        options = ["新游戏", "继续游戏", "荣誉殿堂", "游戏百科", "退出"]
        has_save = save_system.has_any_save()

        for i, text in enumerate(options):
            y = 260 + i * 60
            rect = pygame.Rect(SCREEN_WIDTH // 2 - 140, y - 18, 280, 48)

            can_select = True
            if i == 1 and not has_save:
                can_select = False

            if i == selected and can_select:
                pygame.draw.rect(surface, (40, 40, 60), rect, border_radius=8)
                pygame.draw.rect(surface, GOLD, rect, 2, border_radius=8)
                color = GOLD
            elif not can_select:
                pygame.draw.rect(surface, (20, 20, 25), rect, border_radius=8)
                color = (60, 60, 60)
            else:
                pygame.draw.rect(surface, (25, 25, 40), rect, border_radius=8)
                pygame.draw.rect(surface, (60, 60, 80), rect, 1, border_radius=8)
                color = WHITE

            rendered = self.font_large.render(text, True, color)
            text_rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, y + 6))
            surface.blit(rendered, text_rect)

        hint = self.font_small.render("W/S 选择 | Enter 确认", True, (80, 80, 100))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        surface.blit(hint, hint_rect)

        changelog = self.font_small.render("v0.1: 角色技能系统 | 商店重做 | 存档功能 | 属性面板 | 游戏百科", True, (60, 60, 80))
        changelog_rect = changelog.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 28))
        surface.blit(changelog, changelog_rect)

    def draw_hall_of_fame(self, surface, records):
        surface.fill((5, 5, 15))

        title = self.font_title.render("荣誉殿堂", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        surface.blit(title, title_rect)

        if not records:
            empty = self.font.render("暂无记录，去挑战吧!", True, GRAY)
            empty_rect = empty.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            surface.blit(empty, empty_rect)
        else:
            headers = ["排名", "角色", "难度", "波次", "击杀", "时间", "日期"]
            col_x = [80, 180, 280, 380, 470, 570, 700]
            for j, h in enumerate(headers):
                text = self.font_small.render(h, True, GRAY)
                surface.blit(text, (col_x[j], 100))

            pygame.draw.line(surface, (50, 50, 70), (60, 120), (SCREEN_WIDTH - 60, 120))

            rank_colors = [GOLD, (192, 192, 192), (205, 127, 50)]
            for i, record in enumerate(records[:15]):
                y = 135 + i * 32
                color = rank_colors[i] if i < 3 else WHITE
                time_min = int(record.get("total_time", 0)) // 60
                time_sec = int(record.get("total_time", 0)) % 60

                texts = [
                    f"#{i + 1}",
                    record.get("character", "?"),
                    record.get("difficulty", "?"),
                    f"第{record.get('wave', 0)}波",
                    str(record.get("kills", 0)),
                    f"{time_min:02d}:{time_sec:02d}",
                    record.get("date", ""),
                ]
                for j, t in enumerate(texts):
                    rendered = self.font_small.render(t, True, color)
                    surface.blit(rendered, (col_x[j], y))

        hint = self.font_small.render("ESC 返回", True, (80, 80, 100))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        surface.blit(hint, hint_rect)

    def draw_game_guide(self, surface, page):
        surface.fill((5, 5, 15))

        tabs = ["操作说明", "角色技能", "敌人图鉴", "升级系统"]
        tab_width = 160
        total_tab_width = len(tabs) * tab_width
        tab_start_x = (SCREEN_WIDTH - total_tab_width) // 2

        for i, tab_name in enumerate(tabs):
            x = tab_start_x + i * tab_width
            rect = pygame.Rect(x, 20, tab_width - 10, 36)
            if i == page:
                pygame.draw.rect(surface, (50, 50, 70), rect, border_radius=4)
                pygame.draw.rect(surface, GOLD, rect, 2, border_radius=4)
                color = GOLD
            else:
                pygame.draw.rect(surface, (25, 25, 40), rect, border_radius=4)
                color = GRAY
            text = self.font.render(tab_name, True, color)
            text_rect = text.get_rect(center=rect.center)
            surface.blit(text, text_rect)

        content_y = 80
        if page == 0:
            lines = [
                ("操作按键", GOLD),
                ("", WHITE),
                ("WASD - 移动角色", WHITE),
                ("E - 主动技能（短冷却）", CYAN),
                ("空格 - 大招（需充能）", YELLOW),
                ("C - 查看详细属性", GREEN),
                ("ESC - 暂停菜单", GRAY),
                ("", WHITE),
                ("游戏机制", GOLD),
                ("", WHITE),
                ("自动攻击最近的敌人", WHITE),
                ("击杀敌人掉落经验球和金币", WHITE),
                ("经验升级后选择强化", WHITE),
                ("每3波开启商店，可花金币购买装备", WHITE),
                ("Boss每5波出现一次", RED),
            ]
            for i, (line, color) in enumerate(lines):
                if line:
                    text = self.font.render(line, True, color)
                    surface.blit(text, (100, content_y + i * 30))

        elif page == 1:
            from settings import CHARACTER_CONFIGS
            chars = list(CHARACTER_CONFIGS.items())
            for i, (key, config) in enumerate(chars):
                x = 80 + i * 400
                y = content_y + 20
                pygame.draw.circle(surface, config["color"], (x + 30, y + 30), 20)
                name_text = self.font_large.render(config["name"], True, config["color"])
                surface.blit(name_text, (x + 60, y + 15))

                info_lines = [
                    f"类型: {config['description']}",
                    f"HP: {config['hp']}  移速: {config['speed']}",
                    f"攻击: {config['attack_damage']}  攻速: {config['attack_rate']}/s",
                    f"",
                    f"技能 [E]: {config['skill_name']}",
                    f"  {config['skill_desc']}",
                    f"  冷却: {config['skill_cooldown']}秒",
                    f"",
                    f"大招 [空格]: {config['ultimate_name']}",
                    f"  {config['ultimate_desc']}",
                    f"  冷却: {config['ultimate_cooldown']}秒  伤害: {config['ultimate_damage']}",
                ]
                for j, line in enumerate(info_lines):
                    if line:
                        c = CYAN if "技能" in line else YELLOW if "大招" in line else WHITE
                        text = self.font_small.render(line, True, c)
                        surface.blit(text, (x + 10, y + 65 + j * 22))

        elif page == 2:
            from settings import ENEMY_TYPES
            enemies = list(ENEMY_TYPES.items())
            col = 0
            row = 0
            for i, (name, config) in enumerate(enemies):
                x = 80 + col * 320
                y = content_y + 10 + row * 80
                pygame.draw.circle(surface, config["color"], (x + 15, y + 20), config["radius"] // 2 + 4)
                display_name = name.replace("_", " ").title()
                text = self.font.render(display_name, True, config["color"])
                surface.blit(text, (x + 40, y + 5))
                stats = f"HP:{config['hp']} 伤害:{config['damage']} 速度:{config['speed']} 经验:{config['exp']}"
                stats_text = self.font_small.render(stats, True, GRAY)
                surface.blit(stats_text, (x + 40, y + 30))
                col += 1
                if col >= 3:
                    col = 0
                    row += 1

        elif page == 3:
            lines = [
                ("升级系统", GOLD),
                ("", WHITE),
                ("击杀敌人获得经验 → 升级后从3个选项中选择强化", WHITE),
                ("", WHITE),
                ("稀有度:", GOLD),
                ("  普通 - 基础属性提升", (200, 200, 200)),
                ("  稀有 - 较强的属性组合", (100, 150, 255)),
                ("  史诗 - 强力效果，可能有代价", (200, 100, 255)),
                ("  传说 - 极其强大的复合效果", (255, 200, 50)),
                ("", WHITE),
                ("商店系统", GOLD),
                ("", WHITE),
                ("每3波自动开启铁铺商店", WHITE),
                ("每件物品有购买次数限制", WHITE),
                ("花费金币可刷新商品（费用递增）", WHITE),
                ("物品包含永久属性、特殊被动和消耗品", WHITE),
            ]
            for i, (line, color) in enumerate(lines):
                if line:
                    text = self.font.render(line, True, color)
                    surface.blit(text, (100, content_y + i * 28))

        hint = self.font_small.render("◀ A/D 切换页面 ▶ | ESC 返回", True, (80, 80, 100))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        surface.blit(hint, hint_rect)

    def draw_save_load_menu(self, surface, slots, selected, mode):
        surface.fill((5, 5, 15))

        title_text = "选择存档" if mode == "save" else "读取存档"
        title = self.font_title.render(title_text, True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 60))
        surface.blit(title, title_rect)

        for i in range(3):
            slot_info = slots[i]
            y = 140 + i * 150
            rect = pygame.Rect(SCREEN_WIDTH // 2 - 250, y, 500, 120)

            if i == selected:
                pygame.draw.rect(surface, (40, 40, 60), rect, border_radius=8)
                pygame.draw.rect(surface, GOLD, rect, 2, border_radius=8)
            else:
                pygame.draw.rect(surface, (25, 25, 40), rect, border_radius=8)
                pygame.draw.rect(surface, (60, 60, 80), rect, 1, border_radius=8)

            slot_label = self.font.render(f"存档 {i + 1}", True, GOLD if i == selected else WHITE)
            surface.blit(slot_label, (rect.x + 20, rect.y + 15))

            if slot_info:
                from settings import CHARACTER_CONFIGS
                char_name = CHARACTER_CONFIGS.get(slot_info["character_type"], {}).get("name", slot_info["character_type"])
                info_lines = [
                    f"角色: {char_name}  等级: Lv.{slot_info['level']}",
                    f"波次: 第{slot_info['wave']}波  击杀: {slot_info['kills']}",
                    f"日期: {slot_info['date']}",
                ]
                for j, line in enumerate(info_lines):
                    text = self.font_small.render(line, True, WHITE)
                    surface.blit(text, (rect.x + 20, rect.y + 45 + j * 22))
            else:
                empty = self.font.render("空存档", True, (60, 60, 60))
                surface.blit(empty, (rect.x + 20, rect.y + 55))

        hint = self.font_small.render("W/S 选择 | Enter 确认 | ESC 返回", True, (80, 80, 100))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        surface.blit(hint, hint_rect)

    def draw_attribute_panel(self, surface, player, weapon):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        title = self.font_large.render("详细属性", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 40))
        surface.blit(title, title_rect)

        from settings import CHARACTER_CONFIGS
        config = CHARACTER_CONFIGS[player.character_type]

        left_x = 120
        right_x = SCREEN_WIDTH // 2 + 80
        start_y = 90

        section_l = self.font.render("基础属性", True, GREEN)
        surface.blit(section_l, (left_x, start_y))
        section_r = self.font.render("攻击属性", True, RED)
        surface.blit(section_r, (right_x, start_y))

        left_stats = [
            ("生命值", f"{int(player.hp)} / {player.max_hp}"),
            ("移动速度", f"{config['speed']} + {player.speed_bonus} = {config['speed'] + player.speed_bonus}"),
            ("护甲", f"{player.armor}"),
            ("暴击率", f"{int(player.crit_chance * 100)}%"),
            ("暴击伤害", f"{int(player.crit_damage * 100)}%"),
            ("吸血", f"{int(player.lifesteal * 100)}%"),
            ("生命恢复", f"{player.hp_regen}/秒"),
            ("拾取范围", f"100 + {player.attract_bonus} = {100 + player.attract_bonus}"),
            ("受伤倍率", f"x{player.damage_taken_mult:.2f}"),
        ]

        right_stats = [
            ("伤害", f"{config['attack_damage']} + {player.damage_bonus} = {player.get_attack_damage()}"),
            ("攻击速度", f"{player.get_attack_rate():.1f}/秒"),
            ("攻击范围", f"{config['attack_range']} + {player.range_bonus} = {player.get_attack_range()}"),
            ("", ""),
            ("技能", f"{config['skill_name']} ({config['skill_cooldown']}秒CD)"),
            ("大招", f"{config['ultimate_name']} ({config['ultimate_cooldown']}秒CD)"),
            ("大招充能", f"{int(player.get_ultimate_progress() * 100)}%"),
            ("", ""),
            ("等级", f"Lv.{player.level}"),
            ("击杀数", f"{player.kills}"),
            ("金币", f"{player.coins}"),
        ]

        for i, (label, value) in enumerate(left_stats):
            y = start_y + 35 + i * 30
            label_text = self.font_small.render(f"{label}:", True, GRAY)
            surface.blit(label_text, (left_x, y))
            val_text = self.font_small.render(value, True, WHITE)
            surface.blit(val_text, (left_x + 100, y))

        for i, (label, value) in enumerate(right_stats):
            y = start_y + 35 + i * 30
            if label:
                label_text = self.font_small.render(f"{label}:", True, GRAY)
                surface.blit(label_text, (right_x, y))
                val_text = self.font_small.render(value, True, WHITE)
                surface.blit(val_text, (right_x + 100, y))

        passive_y = start_y + 380
        passive_title = self.font.render("被动效果", True, CYAN)
        surface.blit(passive_title, (left_x, passive_y))
        if player.passives:
            for i, passive in enumerate(player.passives):
                text = self.font_small.render(f"- {passive.get('name', '?')}", True, (180, 180, 200))
                surface.blit(text, (left_x + 10, passive_y + 30 + i * 22))
        else:
            text = self.font_small.render("暂无被动效果", True, (80, 80, 80))
            surface.blit(text, (left_x + 10, passive_y + 30))

        hint = self.font_small.render("按 C 关闭", True, (80, 80, 100))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        surface.blit(hint, hint_rect)
