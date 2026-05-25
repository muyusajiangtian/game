import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, RED, GREEN, YELLOW, GRAY, GOLD, DARK_GRAY, LIGHT_BLUE
)


class UI:
    def __init__(self):
        pygame.font.init()
        font_name = "C:/Windows/Fonts/msyh.ttc"
        try:
            self.font = pygame.font.Font(font_name, 18)
            self.font_large = pygame.font.Font(font_name, 28)
            self.font_title = pygame.font.Font(font_name, 48)
            self.font_small = pygame.font.Font(font_name, 14)
        except FileNotFoundError:
            self.font = pygame.font.Font(None, 18)
            self.font_large = pygame.font.Font(None, 28)
            self.font_title = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 14)

    def draw_hud(self, surface, player, weapon, wave_manager, bullet_count):
        # 血条
        bar_x, bar_y = 20, 20
        bar_width, bar_height = 200, 20
        hp_ratio = player.hp / player.max_hp
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(surface, RED, (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
        hp_text = self.font_small.render(f"HP: {int(player.hp)}/{player.max_hp}", True, WHITE)
        surface.blit(hp_text, (bar_x + 5, bar_y + 2))

        # 经验条
        exp_y = bar_y + bar_height + 5
        exp_ratio = player.exp / player.exp_to_level
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, exp_y, bar_width, 12))
        pygame.draw.rect(surface, LIGHT_BLUE, (bar_x, exp_y, int(bar_width * exp_ratio), 12))
        pygame.draw.rect(surface, WHITE, (bar_x, exp_y, bar_width, 12), 1)
        exp_text = self.font_small.render(f"EXP: {player.exp}/{player.exp_to_level}", True, WHITE)
        surface.blit(exp_text, (bar_x + 5, exp_y - 1))

        # 等级
        level_text = self.font.render(f"Lv.{player.level}", True, GOLD)
        surface.blit(level_text, (bar_x + bar_width + 10, bar_y))

        # 波次信息
        wave_text = self.font.render(f"波次: {wave_manager.wave}", True, WHITE)
        surface.blit(wave_text, (SCREEN_WIDTH - 150, 20))
        time_text = self.font_small.render(
            f"时间: {int(wave_manager.total_time)}s", True, GRAY
        )
        surface.blit(time_text, (SCREEN_WIDTH - 150, 45))

        # 武器信息
        info_y = SCREEN_HEIGHT - 80
        weapon_info = [
            f"伤害: {weapon.damage}",
            f"射速: {weapon.fire_rate:.1f}/s",
            f"射程: {weapon.range}",
            f"子弹: {bullet_count}/100",
        ]
        for i, text in enumerate(weapon_info):
            rendered = self.font_small.render(text, True, WHITE)
            surface.blit(rendered, (20, info_y + i * 16))

        # 玩家属性
        player_info = [
            f"移速: {player.speed + player.speed_bonus}",
            f"护甲: {player.armor}",
            f"恢复: {player.hp_regen}/s",
            f"拾取: {player.get_attract_range()}",
        ]
        for i, text in enumerate(player_info):
            rendered = self.font_small.render(text, True, WHITE)
            surface.blit(rendered, (150, info_y + i * 16))

    def draw_upgrade_menu(self, surface, choices):
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(160)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        # 标题
        title = self.font_large.render("选择升级", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        surface.blit(title, title_rect)

        hint = self.font_small.render("点击卡片 或 按数字键 1/2/3 选择", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, 180))
        surface.blit(hint, hint_rect)

        # 鼠标位置用于高亮
        mouse_pos = pygame.mouse.get_pos()

        # 选项卡片
        for i, choice in enumerate(choices):
            x = SCREEN_WIDTH // 2 - 150
            y = 220 + i * 100
            width, height = 300, 80
            rect = pygame.Rect(x, y, width, height)

            # 悬停高亮
            if rect.collidepoint(mouse_pos):
                pygame.draw.rect(surface, (50, 50, 70), rect)
                pygame.draw.rect(surface, WHITE, rect, 2)
            else:
                pygame.draw.rect(surface, DARK_GRAY, rect)
                pygame.draw.rect(surface, GOLD, rect, 2)

            # 序号
            num_text = self.font.render(f"[{i + 1}]", True, YELLOW)
            surface.blit(num_text, (x + 10, y + 10))

            # 名称
            name_text = self.font.render(choice["name"], True, WHITE)
            surface.blit(name_text, (x + 50, y + 10))

            # 描述
            desc_text = self.font_small.render(choice["description"], True, GRAY)
            surface.blit(desc_text, (x + 50, y + 40))

            # 类别
            cat = "武器" if choice["category"] == "weapon" else "角色"
            cat_color = LIGHT_BLUE if choice["category"] == "weapon" else GREEN
            cat_text = self.font_small.render(f"[{cat}]", True, cat_color)
            surface.blit(cat_text, (x + 230, y + 10))

    def get_upgrade_click(self, mouse_pos, num_choices):
        """检测鼠标点击了哪个升级卡片，返回索引或None"""
        for i in range(num_choices):
            x = SCREEN_WIDTH // 2 - 150
            y = 220 + i * 100
            rect = pygame.Rect(x, y, 300, 80)
            if rect.collidepoint(mouse_pos):
                return i
        return None

    def draw_game_over(self, surface, player, wave_manager):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        title = self.font_title.render("GAME OVER", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60))
        surface.blit(title, title_rect)

        stats = [
            f"存活时间: {int(wave_manager.total_time)}秒",
            f"达到等级: {player.level}",
            f"到达波次: {wave_manager.wave}",
        ]
        for i, text in enumerate(stats):
            rendered = self.font.render(text, True, WHITE)
            rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + i * 30))
            surface.blit(rendered, rect)

        restart = self.font.render("按 R 重新开始", True, YELLOW)
        restart_rect = restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120))
        surface.blit(restart, restart_rect)
