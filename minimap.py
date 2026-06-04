import pygame
import math
from settings import TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT


class Minimap:
    def __init__(self):
        self.size = 180
        self.margin = 10
        self.bg_color = (15, 15, 25)
        self.border_color = (60, 60, 80)

    def draw(self, surface, dungeon, current_room, player_x, player_y):
        if not dungeon or not dungeon.rooms:
            return

        map_surf = pygame.Surface((self.size, self.size))
        map_surf.fill(self.bg_color)
        map_surf.set_alpha(210)

        total_w = dungeon.map_width * TILE_SIZE
        total_h = dungeon.map_height * TILE_SIZE
        scale_x = (self.size - 20) / total_w
        scale_y = (self.size - 20) / total_h
        scale = min(scale_x, scale_y)
        offset_x = 10
        offset_y = 10

        for room in dungeon.rooms:
            if not room.explored:
                has_explored_neighbor = any(n.explored for n in room.connected_rooms)
                if has_explored_neighbor:
                    rx = int(room.tx * TILE_SIZE * scale) + offset_x
                    ry = int(room.ty * TILE_SIZE * scale) + offset_y
                    rw = max(4, int(room.tw * TILE_SIZE * scale))
                    rh = max(4, int(room.th * TILE_SIZE * scale))
                    pygame.draw.rect(map_surf, (50, 50, 50), (rx, ry, rw, rh), 1)
                    cx = rx + rw // 2
                    cy = ry + rh // 2
                    font = pygame.font.Font(None, 12)
                    text = font.render("?", True, (120, 120, 120))
                    map_surf.blit(text, (cx - 2, cy - 4))
                continue

            rx = int(room.tx * TILE_SIZE * scale) + offset_x
            ry = int(room.ty * TILE_SIZE * scale) + offset_y
            rw = max(4, int(room.tw * TILE_SIZE * scale))
            rh = max(4, int(room.th * TILE_SIZE * scale))

            if room is current_room:
                color = (80, 200, 80)
            elif room.room_type == "boss":
                color = (200, 50, 50) if not room.cleared else (100, 40, 40)
            elif room.room_type == "treasure":
                color = (200, 180, 50) if not room.cleared else (100, 90, 30)
            elif room.room_type == "entrance":
                color = (80, 130, 200)
            else:
                color = (70, 70, 90) if room.cleared else (100, 80, 80)

            pygame.draw.rect(map_surf, color, (rx, ry, rw, rh))
            pygame.draw.rect(map_surf, (120, 120, 140), (rx, ry, rw, rh), 1)

            for neighbor in room.connected_rooms:
                if neighbor.explored:
                    cx1 = rx + rw // 2
                    cy1 = ry + rh // 2
                    nx = int(neighbor.tx * TILE_SIZE * scale) + offset_x
                    ny = int(neighbor.ty * TILE_SIZE * scale) + offset_y
                    nw = max(4, int(neighbor.tw * TILE_SIZE * scale))
                    nh = max(4, int(neighbor.th * TILE_SIZE * scale))
                    cx2 = nx + nw // 2
                    cy2 = ny + nh // 2
                    pygame.draw.line(map_surf, (60, 60, 80), (cx1, cy1), (cx2, cy2), 1)

        px = int(player_x * scale) + offset_x
        py = int(player_y * scale) + offset_y
        pygame.draw.circle(map_surf, (255, 255, 255), (px, py), 3)
        pygame.draw.circle(map_surf, (200, 255, 200), (px, py), 2)

        pygame.draw.rect(map_surf, self.border_color, (0, 0, self.size, self.size), 2)

        dest_x = SCREEN_WIDTH - self.size - self.margin
        dest_y = self.margin
        surface.blit(map_surf, (dest_x, dest_y))
