import pygame
import math
import random
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    CHARACTER_CONFIGS, DIFFICULTY_CONFIGS,
    TILE_SIZE, TILE_FLOOR, TILE_WALL, TILE_DOOR, TILE_DOOR_LOCKED,
    TILE_STAIRS, TILE_VOID
)
from player import Player
from weapon import Weapon, UltimateSystem
from bullet import Bullet, MeleeSlash, MagicOrb
from enemy import Enemy, EnemyProjectile
from experience import ExpOrb, Coin
from wave_manager import WaveManager
from upgrade import UpgradeSystem, ShopSystem
from ui import UI
from particles import ParticleSystem
from skill import SkillSystem
from save_system import SaveSystem
from dungeon import DungeonFloor
from minimap import Minimap


class ScreenShake:
    def __init__(self):
        self.offset_x = 0
        self.offset_y = 0
        self.intensity = 0
        self.duration = 0
        self.timer = 0

    def trigger(self, intensity=5, duration=0.2):
        self.intensity = intensity
        self.duration = duration
        self.timer = 0

    def update(self, dt):
        if self.timer < self.duration:
            self.timer += dt
            progress = 1.0 - (self.timer / self.duration)
            self.offset_x = random.uniform(-1, 1) * self.intensity * progress
            self.offset_y = random.uniform(-1, 1) * self.intensity * progress
        else:
            self.offset_x = 0
            self.offset_y = 0


class Game:
    def __init__(self):
        pygame.init()
        pygame.key.stop_text_input()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.running = True

        # 游戏状态
        self.state = "main_menu"
        self.menu_selected = 0
        self.selected_character = 0
        self.selected_difficulty = 1
        self.character_type = None
        self.difficulty_key = None
        self.difficulty_config = None

        # 游戏对象
        self.player = None
        self.weapon = None
        self.bullets = None
        self.enemies = None
        self.exp_orbs = None
        self.coins = None
        self.wave_manager = None
        self.upgrade_system = None
        self.ultimate_system = None
        self.shop_system = None
        self.particles = None
        self.screen_shake = None
        self.game_over = False
        self.paused = False
        self.pause_selected = 0
        self.last_wave = 0
        self.show_attributes = False
        self.save_system = SaveSystem()
        self.save_selected = 0
        self.guide_page = 0

        # 地牢系统
        self.dungeon = None
        self.minimap = Minimap()
        self.floor_number = 1
        self.current_room = None
        self.last_room = None
        self.camera_x = 0.0
        self.camera_y = 0.0
        self.room_announce_timer = 0.0
        self.room_announce_text = ""
        self.floor_transition = False
        self.floor_transition_timer = 0.0

    def start_game(self):
        characters = list(CHARACTER_CONFIGS.keys())
        difficulties = list(DIFFICULTY_CONFIGS.keys())
        self.character_type = characters[self.selected_character]
        self.difficulty_key = difficulties[self.selected_difficulty]
        self.difficulty_config = DIFFICULTY_CONFIGS[self.difficulty_key]

        self.floor_number = 1
        self.dungeon = DungeonFloor(self.floor_number)

        spawn_x = self.dungeon.entrance_room.center_px
        spawn_y = self.dungeon.entrance_room.center_py

        self.player = Player(spawn_x, spawn_y, self.character_type, self.difficulty_config)
        self.player.dungeon = self.dungeon
        self.weapon = Weapon(self.player)
        self.bullets = []
        self.enemies = []
        self.exp_orbs = []
        self.coins = []
        self.wave_manager = WaveManager(self.difficulty_config)
        self.wave_manager.floor_number = self.floor_number
        self.upgrade_system = UpgradeSystem(self.character_type)
        self.ultimate_system = UltimateSystem()
        self.skill_system = SkillSystem()
        self.shop_system = ShopSystem()
        self.particles = ParticleSystem()
        self.screen_shake = ScreenShake()
        self.game_over = False
        self.last_wave = 1
        self.current_room = self.dungeon.entrance_room
        self.last_room = self.dungeon.entrance_room
        self.camera_x = spawn_x - SCREEN_WIDTH // 2
        self.camera_y = spawn_y - SCREEN_HEIGHT // 2
        self.floor_transition = False
        self.floor_transition_timer = 0.0

        self._announce_room("入口大厅")
        self.state = "playing"

    def _announce_room(self, text):
        self.room_announce_text = text
        self.room_announce_timer = 2.0

    def _go_next_floor(self):
        self.floor_transition = True
        self.floor_transition_timer = 1.0
        self.floor_number += 1
        self.dungeon = DungeonFloor(self.floor_number)

        spawn_x = self.dungeon.entrance_room.center_px
        spawn_y = self.dungeon.entrance_room.center_py
        self.player.x = spawn_x
        self.player.y = spawn_y
        self.player.dungeon = self.dungeon
        self.wave_manager.floor_number = self.floor_number

        self.bullets = []
        self.enemies = []
        self.exp_orbs = []
        self.coins = []

        self.current_room = self.dungeon.entrance_room
        self.last_room = self.dungeon.entrance_room
        self.camera_x = spawn_x - SCREEN_WIDTH // 2
        self.camera_y = spawn_y - SCREEN_HEIGHT // 2

        self._announce_room(f"地下 {self.floor_number} 层")

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            if dt > 0.05:
                dt = 0.05

            self._process_events()

            if self.state == "playing":
                self.ui.update(dt)
                self.screen_shake.update(dt)
                self.particles.update(dt)

                if self.room_announce_timer > 0:
                    self.room_announce_timer -= dt

                if self.floor_transition:
                    self.floor_transition_timer -= dt
                    if self.floor_transition_timer <= 0:
                        self.floor_transition = False

                if not self.game_over and not self.paused and not self.upgrade_system.choosing and not self.shop_system.active and not self.show_attributes and not self.floor_transition:
                    self._update_input()
                    self._update(dt)

            self._draw()

        pygame.quit()

    def _process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if self.state == "main_menu":
                    self._handle_main_menu_input(event)
                elif self.state == "character_select":
                    self._handle_character_select_input(event)
                elif self.state == "difficulty_select":
                    self._handle_difficulty_select_input(event)
                elif self.state == "hall_of_fame":
                    self._handle_hall_of_fame_input(event)
                elif self.state == "game_guide":
                    self._handle_game_guide_input(event)
                elif self.state == "load_menu":
                    self._handle_load_menu_input(event)
                elif self.state == "save_menu":
                    self._handle_save_menu_input(event)
                elif self.state == "playing":
                    self._handle_playing_input(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == "playing" and event.button == 1:
                    if self.upgrade_system.choosing:
                        clicked = self.ui.get_upgrade_click(event.pos, len(self.upgrade_system.choices))
                        if clicked is not None:
                            self.upgrade_system.select(clicked, self.player, self.weapon)
                            self.particles.emit_level_up(self.player.x, self.player.y)
                    elif self.shop_system.active:
                        clicked = self.ui.get_shop_click(event.pos, len(self.shop_system.items))
                        if clicked is not None:
                            if self.shop_system.buy(clicked, self.player):
                                self.particles.emit_coin_pickup(self.player.x, self.player.y)

    def _handle_character_select_input(self, event):
        num_chars = len(CHARACTER_CONFIGS)
        if event.key in (pygame.K_a, pygame.K_LEFT):
            self.selected_character = (self.selected_character - 1) % num_chars
        elif event.key in (pygame.K_d, pygame.K_RIGHT):
            self.selected_character = (self.selected_character + 1) % num_chars
        elif event.key == pygame.K_RETURN:
            self.state = "difficulty_select"
        elif event.key == pygame.K_ESCAPE:
            self.state = "main_menu"

    def _handle_difficulty_select_input(self, event):
        num_diffs = len(DIFFICULTY_CONFIGS)
        if event.key in (pygame.K_a, pygame.K_LEFT):
            self.selected_difficulty = (self.selected_difficulty - 1) % num_diffs
        elif event.key in (pygame.K_d, pygame.K_RIGHT):
            self.selected_difficulty = (self.selected_difficulty + 1) % num_diffs
        elif event.key == pygame.K_RETURN:
            self.start_game()
        elif event.key == pygame.K_ESCAPE:
            self.state = "character_select"

    def _handle_main_menu_input(self, event):
        menu_items = 5
        if event.key in (pygame.K_w, pygame.K_UP):
            self.menu_selected = (self.menu_selected - 1) % menu_items
        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self.menu_selected = (self.menu_selected + 1) % menu_items
        elif event.key == pygame.K_RETURN:
            if self.menu_selected == 0:
                self.state = "character_select"
            elif self.menu_selected == 1:
                if self.save_system.has_any_save():
                    self.state = "load_menu"
                    self.save_selected = 0
            elif self.menu_selected == 2:
                self.state = "hall_of_fame"
            elif self.menu_selected == 3:
                self.state = "game_guide"
                self.guide_page = 0
            elif self.menu_selected == 4:
                self.running = False

    def _handle_hall_of_fame_input(self, event):
        if event.key == pygame.K_ESCAPE:
            self.state = "main_menu"

    def _handle_game_guide_input(self, event):
        if event.key == pygame.K_ESCAPE:
            self.state = "main_menu"
        elif event.key in (pygame.K_d, pygame.K_RIGHT):
            self.guide_page = min(3, self.guide_page + 1)
        elif event.key in (pygame.K_a, pygame.K_LEFT):
            self.guide_page = max(0, self.guide_page - 1)

    def _handle_load_menu_input(self, event):
        if event.key == pygame.K_ESCAPE:
            self.state = "main_menu"
        elif event.key in (pygame.K_w, pygame.K_UP):
            self.save_selected = (self.save_selected - 1) % 3
        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self.save_selected = (self.save_selected + 1) % 3
        elif event.key == pygame.K_RETURN:
            slot = self.save_selected + 1
            data = self.save_system.load_game(slot)
            if data:
                self._load_from_save(data)

    def _handle_save_menu_input(self, event):
        if event.key == pygame.K_ESCAPE:
            self.state = "playing"
            self.paused = True
        elif event.key in (pygame.K_w, pygame.K_UP):
            self.save_selected = (self.save_selected - 1) % 3
        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self.save_selected = (self.save_selected + 1) % 3
        elif event.key == pygame.K_RETURN:
            slot = self.save_selected + 1
            self._save_current_game(slot)
            self.state = "main_menu"

    def _handle_playing_input(self, event):
        if self.game_over:
            if event.key == pygame.K_r:
                self.state = "character_select"
                self.game_over = False
            return
        elif self.paused:
            if event.key == pygame.K_ESCAPE:
                self.paused = False
            elif event.key in (pygame.K_w, pygame.K_UP):
                self.pause_selected = (self.pause_selected - 1) % 4
            elif event.key in (pygame.K_s, pygame.K_DOWN):
                self.pause_selected = (self.pause_selected + 1) % 4
            elif event.key == pygame.K_RETURN:
                if self.pause_selected == 0:
                    self.paused = False
                elif self.pause_selected == 1:
                    self.paused = False
                    self.state = "save_menu"
                    self.save_selected = 0
                elif self.pause_selected == 2:
                    self.paused = False
                    self.start_game()
                elif self.pause_selected == 3:
                    self.paused = False
                    self.state = "main_menu"
        elif self.shop_system.active:
            if event.key == pygame.K_ESCAPE:
                self.shop_system.close_shop()
            elif event.key == pygame.K_r:
                self.shop_system.refresh(self.player)
            elif event.key in (pygame.K_1, pygame.K_KP1):
                if self.shop_system.buy(0, self.player):
                    self.particles.emit_coin_pickup(self.player.x, self.player.y)
            elif event.key in (pygame.K_2, pygame.K_KP2):
                if self.shop_system.buy(1, self.player):
                    self.particles.emit_coin_pickup(self.player.x, self.player.y)
            elif event.key in (pygame.K_3, pygame.K_KP3):
                if self.shop_system.buy(2, self.player):
                    self.particles.emit_coin_pickup(self.player.x, self.player.y)
            elif event.key in (pygame.K_4, pygame.K_KP4):
                if self.shop_system.buy(3, self.player):
                    self.particles.emit_coin_pickup(self.player.x, self.player.y)
        elif self.upgrade_system.choosing:
            if event.key in (pygame.K_1, pygame.K_KP1):
                self.upgrade_system.select(0, self.player, self.weapon)
                self.particles.emit_level_up(self.player.x, self.player.y)
            elif event.key in (pygame.K_2, pygame.K_KP2):
                self.upgrade_system.select(1, self.player, self.weapon)
                self.particles.emit_level_up(self.player.x, self.player.y)
            elif event.key in (pygame.K_3, pygame.K_KP3):
                self.upgrade_system.select(2, self.player, self.weapon)
                self.particles.emit_level_up(self.player.x, self.player.y)
        else:
            if event.key == pygame.K_SPACE:
                activated = self.ultimate_system.activate(self.player, self.enemies, self.bullets, self.exp_orbs, self._on_enemy_killed)
                if activated:
                    self.screen_shake.trigger(8, 0.3)
            elif event.key == pygame.K_e:
                activated = self.skill_system.activate(self.player, self.enemies, self.particles, self._on_enemy_killed)
                if activated:
                    self.screen_shake.trigger(4, 0.15)
            elif event.key == pygame.K_c:
                self.show_attributes = not self.show_attributes
            elif event.key == pygame.K_ESCAPE:
                self.paused = True
                self.pause_selected = 0

    def _update_input(self):
        keys = pygame.key.get_pressed()
        dx = 0.0
        dy = 0.0
        if keys[pygame.K_w]:
            dy -= 1.0
        if keys[pygame.K_s]:
            dy += 1.0
        if keys[pygame.K_a]:
            dx -= 1.0
        if keys[pygame.K_d]:
            dx += 1.0

        if dx != 0.0 and dy != 0.0:
            dx *= 0.70710678
            dy *= 0.70710678

        self.player.set_movement(dx, dy)

    def _update(self, dt):
        self.player.update(dt)

        if not self.player.alive:
            if not self.game_over:
                self._record_hall_of_fame()
                # 死亡时删除所有存档，防止读档复活
                for slot in range(1, 4):
                    self.save_system.delete_save(slot)
            self.game_over = True
            self.screen_shake.trigger(12, 0.5)
            return

        # 房间检测和状态机
        self._update_room_state()

        # 检查楼梯
        self._check_stairs()

        # 武器自动攻击
        self.weapon.update(dt, self.player, self.enemies, self.bullets)

        # 设置新子弹的dungeon引用
        for bullet in self.bullets:
            if bullet.dungeon is None:
                bullet.dungeon = self.dungeon

        # 大招效果
        self.ultimate_system.update(dt)

        # 技能效果
        self.skill_system.update(dt)

        # 大招就绪粒子
        if self.player.ultimate_ready and random.random() < 0.1:
            self.particles.emit_ultimate_ready(self.player.x, self.player.y)

        # 子弹碰撞
        alive_bullets = []
        for bullet in self.bullets:
            bullet.update(dt)
            if not bullet.alive:
                continue

            hit_something = False

            if isinstance(bullet, MeleeSlash):
                for enemy in self.enemies:
                    if not enemy.alive or id(enemy) in bullet.hit_enemies:
                        continue
                    dx = bullet.x - enemy.x
                    dy = bullet.y - enemy.y
                    dist_sq = dx * dx + dy * dy
                    if dist_sq < bullet.radius * bullet.radius:
                        # 近战视线检查
                        if bullet.dungeon and not bullet.dungeon.line_of_sight(bullet.x, bullet.y, enemy.x, enemy.y):
                            continue
                        bullet.hit_enemies.add(id(enemy))
                        actual_damage = bullet.damage
                        is_crit = False
                        if self.player.crit_chance > 0 and random.random() < self.player.crit_chance:
                            actual_damage = int(actual_damage * self.player.crit_damage)
                            is_crit = True
                        killed = enemy.take_damage(actual_damage)
                        self.particles.emit_hit_spark(enemy.x, enemy.y)
                        self.particles.add_damage_number(
                            enemy.x, enemy.y - enemy.radius, actual_damage,
                            color=(255, 255, 0) if is_crit else (255, 255, 255),
                            is_crit=is_crit
                        )
                        self.player.charge_ultimate_on_hit()
                        if is_crit and any(p["id"] == "crit_explosion" for p in self.player.passives):
                            self._crit_explosion(enemy.x, enemy.y, actual_damage, enemy)
                        if self.player.lifesteal > 0:
                            heal = actual_damage * self.player.lifesteal
                            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
                            if heal > 1:
                                self.particles.emit_heal(self.player.x, self.player.y, count=3)
                        if killed:
                            self._on_enemy_killed(enemy)
                alive_bullets.append(bullet)

            elif isinstance(bullet, MagicOrb):
                if bullet.exploding:
                    for enemy in self.enemies:
                        if not enemy.alive or id(enemy) in bullet.hit_enemies:
                            continue
                        dx = bullet.x - enemy.x
                        dy = bullet.y - enemy.y
                        dist_sq = dx * dx + dy * dy
                        if dist_sq < bullet.explosion_radius * bullet.explosion_radius:
                            if bullet.dungeon and not bullet.dungeon.line_of_sight(bullet.x, bullet.y, enemy.x, enemy.y):
                                continue
                            bullet.hit_enemies.add(id(enemy))
                            actual_damage = bullet.damage
                            is_crit = False
                            if self.player.crit_chance > 0 and random.random() < self.player.crit_chance:
                                actual_damage = int(actual_damage * self.player.crit_damage)
                                is_crit = True
                            killed = enemy.take_damage(actual_damage)
                            self.particles.add_damage_number(
                                enemy.x, enemy.y - enemy.radius, actual_damage,
                                color=(200, 100, 255) if is_crit else (180, 150, 255),
                                is_crit=is_crit
                            )
                            self.player.charge_ultimate_on_hit()
                            if is_crit and any(p["id"] == "crit_explosion" for p in self.player.passives):
                                self._crit_explosion(enemy.x, enemy.y, actual_damage, enemy)
                            if killed:
                                self._on_enemy_killed(enemy)
                    alive_bullets.append(bullet)
                else:
                    for enemy in self.enemies:
                        if not enemy.alive:
                            continue
                        dx = bullet.x - enemy.x
                        dy = bullet.y - enemy.y
                        dist_sq = dx * dx + dy * dy
                        combined_r = bullet.radius + enemy.radius
                        if dist_sq < combined_r * combined_r:
                            bullet.explode()
                            self.screen_shake.trigger(3, 0.1)
                            hit_something = True
                            break
                    alive_bullets.append(bullet)

            elif isinstance(bullet, Bullet):
                for enemy in self.enemies:
                    if not enemy.alive:
                        continue
                    if bullet.pierce and id(enemy) in bullet.hit_enemies:
                        continue
                    dx = bullet.x - enemy.x
                    dy = bullet.y - enemy.y
                    dist_sq = dx * dx + dy * dy
                    combined_r = bullet.radius + enemy.radius
                    if dist_sq < combined_r * combined_r:
                        actual_damage = bullet.damage
                        is_crit = False
                        if self.player.crit_chance > 0 and random.random() < self.player.crit_chance:
                            actual_damage = int(actual_damage * self.player.crit_damage)
                            is_crit = True
                        killed = enemy.take_damage(actual_damage)
                        self.particles.emit_hit_spark(enemy.x, enemy.y, count=3)
                        self.particles.add_damage_number(
                            enemy.x, enemy.y - enemy.radius, actual_damage,
                            color=(255, 255, 0) if is_crit else (255, 255, 255),
                            is_crit=is_crit
                        )
                        self.player.charge_ultimate_on_hit()
                        if is_crit and any(p["id"] == "crit_explosion" for p in self.player.passives):
                            self._crit_explosion(enemy.x, enemy.y, actual_damage, enemy)
                        if self.player.lifesteal > 0:
                            heal = actual_damage * self.player.lifesteal
                            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
                        if killed:
                            self._on_enemy_killed(enemy)
                        if bullet.pierce:
                            bullet.hit_enemies.add(id(enemy))
                        else:
                            hit_something = True
                            break

                if not hit_something:
                    alive_bullets.append(bullet)

        self.bullets = alive_bullets

        # 更新波次管理器计时
        self.wave_manager.update(dt, self.player, self.enemies)

        # 敌人AI + 碰撞
        alive_enemies = []
        for enemy in self.enemies:
            enemy.update(dt, self.player)
            if not enemy.alive:
                continue

            # 敌人投射物碰撞玩家
            for proj in enemy.projectiles:
                if proj.alive and proj.check_hit_player(self.player):
                    thorns = self.player.take_damage(proj.damage, proj.x, proj.y)
                    proj.alive = False
                    self.screen_shake.trigger(4, 0.15)
                    if thorns and thorns > 0 and enemy.alive:
                        killed = enemy.take_damage(thorns)
                        self.particles.add_damage_number(enemy.x, enemy.y - enemy.radius, thorns, color=(150, 255, 0))
                        if killed:
                            self._on_enemy_killed(enemy)

            # boss特殊攻击
            if enemy.ai_type == "boss_slam" and enemy.get_slam_damage():
                dx = self.player.x - enemy.x
                dy = self.player.y - enemy.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 120:
                    thorns = self.player.take_damage(enemy.damage * 2, enemy.x, enemy.y)
                    self.screen_shake.trigger(10, 0.3)
                    if thorns and thorns > 0 and enemy.alive:
                        enemy.take_damage(thorns)

            if enemy.ai_type == "boss_breath":
                zone = enemy.get_breath_damage_zone()
                if zone:
                    _, _, angle, length, spread = zone
                    dx = self.player.x - enemy.x
                    dy = self.player.y - enemy.y
                    dist = math.sqrt(dx * dx + dy * dy)
                    if dist < length:
                        player_angle = math.atan2(dy, dx)
                        angle_diff = abs(((player_angle - angle + math.pi) % (2 * math.pi)) - math.pi)
                        if angle_diff < spread:
                            thorns = self.player.take_damage(enemy.damage, enemy.x, enemy.y)
                            if thorns and thorns > 0 and enemy.alive:
                                enemy.take_damage(thorns)

            # 普通碰撞
            if enemy.check_collision_with_player(self.player):
                thorns = self.player.take_damage(enemy.damage, enemy.x, enemy.y)
                self.screen_shake.trigger(3, 0.1)
                if thorns and thorns > 0 and enemy.alive:
                    killed = enemy.take_damage(thorns)
                    self.particles.add_damage_number(enemy.x, enemy.y - enemy.radius, thorns, color=(150, 255, 0))
                    if killed:
                        self._on_enemy_killed(enemy)
            if enemy.alive:
                alive_enemies.append(enemy)
        self.enemies = alive_enemies

        # 检查房间清理完成
        self._check_room_cleared()

        # 经验球
        alive_orbs = []
        for orb in self.exp_orbs:
            gained = orb.update(dt, self.player)
            if orb.alive:
                alive_orbs.append(orb)
            elif gained > 0:
                levels = self.player.gain_exp(gained)
                if levels > 0:
                    self.upgrade_system.queue_levels(levels)
                    self.particles.emit_level_up(self.player.x, self.player.y)
                    self.screen_shake.trigger(5, 0.2)
        self.exp_orbs = alive_orbs

        # 金币
        alive_coins = []
        for coin in self.coins:
            gained = coin.update(dt, self.player)
            if coin.alive:
                alive_coins.append(coin)
            elif gained > 0:
                self.player.gain_coins(gained)
                self.particles.emit_coin_pickup(self.player.x, self.player.y)
        self.coins = alive_coins

    def _update_room_state(self):
        room = self.dungeon.get_room_at(self.player.x, self.player.y)

        player_tx = int(self.player.x // TILE_SIZE)
        player_ty = int(self.player.y // TILE_SIZE)

        # 摄像机房间归属：玩家必须在房间内缩1 tile才切换，防止门口抖动
        if room:
            inside_for_camera = (room.tx + 1 <= player_tx <= room.tx + room.tw - 2 and
                                 room.ty + 1 <= player_ty <= room.ty + room.th - 2)
            if inside_for_camera:
                self.current_room = room
            elif self.current_room and not self.current_room.contains_tile(player_tx, player_ty):
                self.current_room = None
        else:
            self.current_room = None

        if room and room != self.last_room:
            room.explored = True

            # 缓冲判断：玩家中心必须在房间内部2 tiles以上才触发锁门
            fully_inside = (room.tx + 2 <= player_tx <= room.tx + room.tw - 3 and
                            room.ty + 2 <= player_ty <= room.ty + room.th - 3)

            if not fully_inside and room.room_type in ("battle", "boss") and not room.cleared:
                return

            self.last_room = room

            if room.room_type == "battle" and not room.cleared and not room.enemies_spawned:
                room.enemies_spawned = True
                self.dungeon.lock_room(room)
                enemies = self.wave_manager.spawn_for_room(room, self.floor_number, self.dungeon)
                self.enemies.extend(enemies)
                self._announce_room("战斗!")
                self.screen_shake.trigger(3, 0.1)

            elif room.room_type == "boss" and not room.cleared and not room.enemies_spawned:
                room.enemies_spawned = True
                self.dungeon.lock_room(room)
                enemies = self.wave_manager.spawn_boss_for_room(room, self.floor_number, self.dungeon)
                self.enemies.extend(enemies)
                self._announce_room("BOSS!")
                self.screen_shake.trigger(6, 0.3)

            elif room.room_type == "treasure" and not room.cleared:
                room.cleared = True
                self.shop_system.open_shop()
                self._announce_room("宝藏室")

            elif room.room_type == "entrance" and not room.explored:
                room.explored = True

    def _check_room_cleared(self):
        if not self.current_room:
            return
        if not self.current_room.locked:
            return

        room_enemies_alive = False
        for enemy in self.enemies:
            if enemy.alive:
                room_enemies_alive = True
                break

        if not room_enemies_alive:
            self.current_room.cleared = True
            self.dungeon.unlock_room(self.current_room)
            self.wave_manager.on_room_cleared()
            self._announce_room("房间清理完成!")

            if self.current_room.room_type == "boss":
                self.dungeon.place_stairs(self.current_room)
                self._announce_room("楼梯出现了!")
                self.screen_shake.trigger(8, 0.3)

    def _check_stairs(self):
        if not self.dungeon.stairs_pos:
            return
        sx, sy = self.dungeon.stairs_pos
        dx = self.player.x - sx
        dy = self.player.y - sy
        dist = math.sqrt(dx * dx + dy * dy)
        if dist < TILE_SIZE:
            self._go_next_floor()

    def _on_enemy_killed(self, enemy):
        self.player.charge_ultimate_on_kill()
        self.particles.emit_death_burst(enemy.x, enemy.y, enemy.color)
        self.exp_orbs.append(ExpOrb(enemy.x, enemy.y, enemy.exp_value))

        # 掉落金币
        if enemy.coin_value > 0:
            for _ in range(enemy.coin_value):
                cx = enemy.x + random.uniform(-10, 10)
                cy = enemy.y + random.uniform(-10, 10)
                self.coins.append(Coin(cx, cy, 1))

        # 史莱姆分裂
        if enemy.enemy_type == "slime" and enemy.split_count > 0 and not enemy.is_split_child:
            for _ in range(2):
                angle = random.uniform(0, math.pi * 2)
                sx = enemy.x + math.cos(angle) * 20
                sy = enemy.y + math.sin(angle) * 20
                child = Enemy(sx, sy, "slime", enemy.difficulty_config)
                child.dungeon = self.dungeon
                child.max_hp = enemy.max_hp // 3
                child.hp = child.max_hp
                child.radius = 10
                child.speed = enemy.speed * 1.3
                child.damage = enemy.damage // 2
                child.split_count = 0
                child.is_split_child = True
                child.exp_value = enemy.exp_value // 3
                child.coin_value = 0
                self.enemies.append(child)

        if enemy.is_boss:
            self.screen_shake.trigger(15, 0.5)

    def _crit_explosion(self, x, y, damage, source_enemy):
        explosion_radius = 80
        explosion_damage = int(damage * 0.5)
        self.particles.emit_hit_spark(x, y, color=(255, 140, 0), count=12)
        self.screen_shake.trigger(3, 0.1)
        for enemy in self.enemies:
            if not enemy.alive or enemy is source_enemy:
                continue
            dx = x - enemy.x
            dy = y - enemy.y
            dist_sq = dx * dx + dy * dy
            if dist_sq < explosion_radius * explosion_radius:
                if self.dungeon and not self.dungeon.line_of_sight(x, y, enemy.x, enemy.y):
                    continue
                killed = enemy.take_damage(explosion_damage)
                self.particles.add_damage_number(
                    enemy.x, enemy.y - enemy.radius, explosion_damage,
                    color=(255, 140, 0)
                )
                if killed:
                    self._on_enemy_killed(enemy)

    def _calculate_camera(self, dt):
        target_x = self.player.x - SCREEN_WIDTH // 2
        target_y = self.player.y - SCREEN_HEIGHT // 2

        if self.current_room:
            room = self.current_room
            room_left = room.tx * TILE_SIZE
            room_top = room.ty * TILE_SIZE
            room_right = (room.tx + room.tw) * TILE_SIZE
            room_bottom = (room.ty + room.th) * TILE_SIZE
            room_pixel_w = room_right - room_left
            room_pixel_h = room_bottom - room_top

            if room_pixel_w <= SCREEN_WIDTH:
                target_x = room_left + room_pixel_w // 2 - SCREEN_WIDTH // 2
            else:
                target_x = max(room_left, min(target_x, room_right - SCREEN_WIDTH))

            if room_pixel_h <= SCREEN_HEIGHT:
                target_y = room_top + room_pixel_h // 2 - SCREEN_HEIGHT // 2
            else:
                target_y = max(room_top, min(target_y, room_bottom - SCREEN_HEIGHT))

        lerp_speed = 8.0
        factor = min(1.0, lerp_speed * dt)
        self.camera_x += (target_x - self.camera_x) * factor
        self.camera_y += (target_y - self.camera_y) * factor

        return self.camera_x + self.screen_shake.offset_x, self.camera_y + self.screen_shake.offset_y

    def _save_current_game(self, slot):
        rooms_explored = [r.explored for r in self.dungeon.rooms]
        rooms_cleared = [r.cleared for r in self.dungeon.rooms]
        rooms_enemies_spawned = [r.enemies_spawned for r in self.dungeon.rooms]
        rooms_locked = [r.locked for r in self.dungeon.rooms]
        state = {
            "character_type": self.character_type,
            "difficulty_key": self.difficulty_key,
            "level": self.player.level,
            "hp": self.player.hp,
            "max_hp": self.player.max_hp,
            "exp": self.player.exp,
            "exp_to_level": self.player.exp_to_level,
            "coins": self.player.coins,
            "total_coins": self.player.total_coins,
            "kills": self.player.kills,
            "wave": self.wave_manager.wave,
            "wave_timer": self.wave_manager.wave_timer,
            "total_time": self.wave_manager.total_time,
            "speed_bonus": self.player.speed_bonus,
            "hp_regen": self.player.hp_regen,
            "attract_bonus": self.player.attract_bonus,
            "armor": self.player.armor,
            "damage_bonus": self.player.damage_bonus,
            "attack_rate_bonus": self.player.attack_rate_bonus,
            "range_bonus": self.player.range_bonus,
            "crit_chance": self.player.crit_chance,
            "lifesteal": self.player.lifesteal,
            "crit_damage": self.player.crit_damage,
            "damage_taken_mult": self.player.damage_taken_mult,
            "applied_upgrades": self.player.applied_upgrades,
            "purchased_items": self.player.purchased_items,
            "floor_number": self.floor_number,
            "dungeon_seed": self.dungeon.seed,
            "rooms_explored": rooms_explored,
            "rooms_cleared": rooms_cleared,
            "rooms_enemies_spawned": rooms_enemies_spawned,
            "rooms_locked": rooms_locked,
            "player_x": self.player.x,
            "player_y": self.player.y,
            "rooms_cleared_count": self.wave_manager.rooms_cleared,
            "skill_cooldown": self.player.skill_cooldown,
            "skill_ready": self.player.skill_ready,
            "ultimate_ready": self.player.ultimate_ready,
            "ultimate_charge": self.player.ultimate_charge,
        }
        self.save_system.save_game(slot, state)

    def _load_from_save(self, data):
        characters = list(CHARACTER_CONFIGS.keys())
        difficulties = list(DIFFICULTY_CONFIGS.keys())
        self.character_type = data["character_type"]
        self.difficulty_key = data["difficulty_key"]
        self.difficulty_config = DIFFICULTY_CONFIGS[self.difficulty_key]

        self.selected_character = characters.index(self.character_type) if self.character_type in characters else 0
        self.selected_difficulty = difficulties.index(self.difficulty_key) if self.difficulty_key in difficulties else 1

        self.floor_number = data.get("floor_number", 1)
        dungeon_seed = data.get("dungeon_seed", None)
        self.dungeon = DungeonFloor(self.floor_number, seed=dungeon_seed)

        rooms_explored = data.get("rooms_explored", [])
        rooms_cleared = data.get("rooms_cleared", [])
        rooms_enemies_spawned = data.get("rooms_enemies_spawned", [])
        rooms_locked = data.get("rooms_locked", [])
        for i, room in enumerate(self.dungeon.rooms):
            if i < len(rooms_explored):
                room.explored = rooms_explored[i]
            if i < len(rooms_cleared):
                room.cleared = rooms_cleared[i]
            if i < len(rooms_enemies_spawned):
                room.enemies_spawned = rooms_enemies_spawned[i]
            elif room.cleared:
                room.enemies_spawned = True
            if i < len(rooms_locked):
                if rooms_locked[i]:
                    self.dungeon.lock_room(room)

        player_x = data.get("player_x", self.dungeon.entrance_room.center_px)
        player_y = data.get("player_y", self.dungeon.entrance_room.center_py)

        self.player = Player(player_x, player_y, self.character_type, self.difficulty_config)
        self.player.dungeon = self.dungeon
        self.weapon = Weapon(self.player)
        self.bullets = []
        self.enemies = []
        self.exp_orbs = []
        self.coins = []
        self.wave_manager = WaveManager(self.difficulty_config)
        self.wave_manager.floor_number = self.floor_number
        self.wave_manager.rooms_cleared = data.get("rooms_cleared_count", 0)
        self.upgrade_system = UpgradeSystem(self.character_type)
        self.ultimate_system = UltimateSystem()
        self.skill_system = SkillSystem()
        self.shop_system = ShopSystem()
        self.particles = ParticleSystem()
        self.screen_shake = ScreenShake()
        self.game_over = False

        self.player.level = data.get("level", 1)
        self.player.hp = data.get("hp", self.player.max_hp)
        self.player.max_hp = data.get("max_hp", self.player.max_hp)
        self.player.exp = data.get("exp", 0)
        self.player.exp_to_level = data.get("exp_to_level", 80)
        self.player.coins = data.get("coins", 0)
        self.player.total_coins = data.get("total_coins", 0)
        self.player.kills = data.get("kills", 0)
        self.player.speed_bonus = data.get("speed_bonus", 0)
        self.player.hp_regen = data.get("hp_regen", 0)
        self.player.attract_bonus = data.get("attract_bonus", 0)
        self.player.armor = data.get("armor", 0)
        self.player.damage_bonus = data.get("damage_bonus", 0)
        self.player.attack_rate_bonus = data.get("attack_rate_bonus", 0.0)
        self.player.range_bonus = data.get("range_bonus", 0)
        self.player.crit_chance = data.get("crit_chance", 0.0)
        self.player.lifesteal = data.get("lifesteal", 0.0)
        self.player.crit_damage = data.get("crit_damage", 2.0)
        self.player.damage_taken_mult = data.get("damage_taken_mult", 1.0)
        self.player.applied_upgrades = data.get("applied_upgrades", [])
        self.player.purchased_items = data.get("purchased_items", [])

        # 恢复技能和大招冷却状态
        self.player.skill_cooldown = data.get("skill_cooldown", 0.0)
        self.player.skill_ready = data.get("skill_ready", True)
        self.player.ultimate_ready = data.get("ultimate_ready", True)
        self.player.ultimate_charge = data.get("ultimate_charge", self.player.ultimate_cooldown_max)

        self.wave_manager.wave = data.get("wave", 1)
        self.wave_manager.wave_timer = data.get("wave_timer", 0)
        self.wave_manager.total_time = data.get("total_time", 0)
        self.last_wave = self.wave_manager.wave

        self.current_room = self.dungeon.get_room_at(player_x, player_y)
        self.last_room = self.current_room
        self.camera_x = player_x - SCREEN_WIDTH // 2
        self.camera_y = player_y - SCREEN_HEIGHT // 2

        # 恢复锁定房间中的敌人
        for room in self.dungeon.rooms:
            if room.locked and room.enemies_spawned and not room.cleared:
                if room.room_type == "boss":
                    enemies = self.wave_manager.spawn_boss_for_room(room, self.floor_number, self.dungeon)
                else:
                    enemies = self.wave_manager.spawn_for_room(room, self.floor_number, self.dungeon)
                self.enemies.extend(enemies)

        self.state = "playing"

    def _record_hall_of_fame(self):
        from settings import CHARACTER_CONFIGS, DIFFICULTY_CONFIGS
        char_name = CHARACTER_CONFIGS[self.character_type]["name"]
        diff_name = DIFFICULTY_CONFIGS[self.difficulty_key]["name"]
        self.save_system.record_run({
            "character": char_name,
            "difficulty": diff_name,
            "wave": self.wave_manager.wave,
            "floor": self.floor_number,
            "kills": self.player.kills,
            "total_time": self.wave_manager.total_time,
            "level": self.player.level,
            "total_coins": self.player.total_coins,
        })

    def _draw(self):
        if self.state == "main_menu":
            self.ui.draw_main_menu(self.screen, self.menu_selected, self.save_system)
            pygame.display.flip()
            return

        if self.state == "hall_of_fame":
            records = self.save_system.get_hall_of_fame()
            self.ui.draw_hall_of_fame(self.screen, records)
            pygame.display.flip()
            return

        if self.state == "game_guide":
            self.ui.draw_game_guide(self.screen, self.guide_page)
            pygame.display.flip()
            return

        if self.state == "load_menu":
            slots = [self.save_system.get_slot_info(i) for i in range(1, 4)]
            self.ui.draw_save_load_menu(self.screen, slots, self.save_selected, "load")
            pygame.display.flip()
            return

        if self.state == "save_menu":
            slots = [self.save_system.get_slot_info(i) for i in range(1, 4)]
            self.ui.draw_save_load_menu(self.screen, slots, self.save_selected, "save")
            pygame.display.flip()
            return

        if self.state == "character_select":
            self.ui.draw_character_select(self.screen, self.selected_character)
            pygame.display.flip()
            return

        if self.state == "difficulty_select":
            self.ui.draw_difficulty_select(self.screen, self.selected_difficulty)
            pygame.display.flip()
            return

        # Playing state
        dt = self.clock.get_time() / 1000.0
        if dt > 0.05:
            dt = 0.05

        self.screen.fill((10, 8, 15))

        camera_x, camera_y = self._calculate_camera(dt)

        self._draw_dungeon(camera_x, camera_y)

        for coin in self.coins:
            coin.draw(self.screen, camera_x, camera_y)

        for orb in self.exp_orbs:
            orb.draw(self.screen, camera_x, camera_y)

        for bullet in self.bullets:
            bullet.draw(self.screen, camera_x, camera_y)

        self.ultimate_system.draw(self.screen, camera_x, camera_y)

        self.skill_system.draw(self.screen, camera_x, camera_y)

        for enemy in self.enemies:
            enemy.draw(self.screen, camera_x, camera_y)

        self.player.draw(self.screen, camera_x, camera_y)

        # 粒子系统
        self.particles.draw(self.screen, camera_x, camera_y)

        # UI
        self.ui.draw_hud(
            self.screen, self.player, self.weapon,
            self.wave_manager, self.ultimate_system
        )

        # 小地图
        self.minimap.draw(self.screen, self.dungeon, self.current_room, self.player.x, self.player.y)

        # 楼层信息
        self._draw_floor_info()

        # 房间公告
        if self.room_announce_timer > 0:
            self._draw_room_announce()

        # 楼层过渡效果
        if self.floor_transition:
            alpha = int(255 * (self.floor_transition_timer / 1.0))
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(alpha)
            self.screen.blit(overlay, (0, 0))

        if self.upgrade_system.choosing:
            self.ui.draw_upgrade_menu(self.screen, self.upgrade_system.choices)

        if self.shop_system.active:
            self.ui.draw_shop(self.screen, self.shop_system, self.player)

        if self.show_attributes:
            self.ui.draw_attribute_panel(self.screen, self.player, self.weapon)

        if self.game_over:
            self.ui.draw_game_over(self.screen, self.player, self.wave_manager)

        if self.paused:
            self.ui.draw_pause_menu(self.screen, self.pause_selected)

        pygame.display.flip()

    def _draw_floor_info(self):
        try:
            font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 16)
        except (FileNotFoundError, OSError):
            font = pygame.font.Font(None, 18)
        text = font.render(f"地下 {self.floor_number} 层", True, (180, 180, 200))
        self.screen.blit(text, (SCREEN_WIDTH - 200, 195))

    def _draw_room_announce(self):
        try:
            font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 28)
        except (FileNotFoundError, OSError):
            font = pygame.font.Font(None, 32)
        alpha = min(1.0, self.room_announce_timer * 2)
        text = font.render(self.room_announce_text, True, (255, 255, 100))
        text.set_alpha(int(alpha * 255))
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(text, rect)

    def _draw_dungeon(self, camera_x, camera_y):
        ts = TILE_SIZE
        start_tx = max(0, int(camera_x // ts))
        start_ty = max(0, int(camera_y // ts))
        end_tx = min(self.dungeon.map_width, int((camera_x + SCREEN_WIDTH) // ts) + 2)
        end_ty = min(self.dungeon.map_height, int((camera_y + SCREEN_HEIGHT) // ts) + 2)

        floor_depth_factor = min(1.0, (self.floor_number - 1) / 10.0)

        for ty in range(start_ty, end_ty):
            for tx in range(start_tx, end_tx):
                tile = self.dungeon.tile_map[ty][tx]
                sx = int(tx * ts - camera_x)
                sy = int(ty * ts - camera_y)

                if tile == TILE_FLOOR:
                    base_r = int(25 + floor_depth_factor * 10)
                    base_g = int(22 + floor_depth_factor * 5)
                    base_b = int(30 + floor_depth_factor * 15)
                    variation = ((tx * 7 + ty * 13) % 5) - 2
                    color = (base_r + variation, base_g + variation, base_b + variation)
                    pygame.draw.rect(self.screen, color, (sx, sy, ts, ts))
                    if (tx + ty) % 6 == 0:
                        pygame.draw.circle(self.screen, (base_r + 8, base_g + 6, base_b + 8),
                                           (sx + ts // 2, sy + ts // 2), 1)

                elif tile == TILE_WALL:
                    wr = int(45 + floor_depth_factor * 20)
                    wg = int(40 + floor_depth_factor * 10)
                    wb = int(55 + floor_depth_factor * 25)
                    variation = ((tx * 11 + ty * 17) % 7) - 3
                    color = (wr + variation, wg + variation, wb + variation)
                    pygame.draw.rect(self.screen, color, (sx, sy, ts, ts))
                    pygame.draw.rect(self.screen, (wr + 15, wg + 12, wb + 15), (sx, sy, ts, ts), 1)
                    if (tx + ty) % 3 == 0:
                        pygame.draw.line(self.screen, (wr - 10, wg - 8, wb - 10),
                                         (sx + 2, sy + ts // 2), (sx + ts - 2, sy + ts // 2), 1)

                elif tile == TILE_DOOR:
                    pygame.draw.rect(self.screen, (25, 22, 30), (sx, sy, ts, ts))
                    pygame.draw.rect(self.screen, (100, 80, 40), (sx + 4, sy + 2, ts - 8, ts - 4))
                    pygame.draw.rect(self.screen, (140, 110, 50), (sx + 4, sy + 2, ts - 8, ts - 4), 2)
                    pygame.draw.circle(self.screen, (200, 180, 80), (sx + ts // 2 + 4, sy + ts // 2), 3)

                elif tile == TILE_DOOR_LOCKED:
                    pygame.draw.rect(self.screen, (25, 22, 30), (sx, sy, ts, ts))
                    pygame.draw.rect(self.screen, (80, 20, 20), (sx + 4, sy + 2, ts - 8, ts - 4))
                    pygame.draw.rect(self.screen, (160, 40, 40), (sx + 4, sy + 2, ts - 8, ts - 4), 2)
                    pygame.draw.line(self.screen, (200, 60, 60),
                                     (sx + 8, sy + 8), (sx + ts - 8, sy + ts - 8), 2)
                    pygame.draw.line(self.screen, (200, 60, 60),
                                     (sx + ts - 8, sy + 8), (sx + 8, sy + ts - 8), 2)

                elif tile == TILE_STAIRS:
                    pygame.draw.rect(self.screen, (25, 22, 30), (sx, sy, ts, ts))
                    pygame.draw.rect(self.screen, (200, 180, 50), (sx + 2, sy + 2, ts - 4, ts - 4))
                    pygame.draw.rect(self.screen, (255, 220, 80), (sx + 2, sy + 2, ts - 4, ts - 4), 2)
                    # 楼梯图案
                    for i in range(3):
                        step_y = sy + 6 + i * 8
                        step_w = ts - 8 - i * 4
                        pygame.draw.rect(self.screen, (180, 150, 30),
                                         (sx + 4 + i * 2, step_y, step_w, 5))
