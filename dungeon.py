import random
import math
from settings import (
    TILE_SIZE, TILE_FLOOR, TILE_WALL, TILE_DOOR, TILE_DOOR_LOCKED,
    TILE_STAIRS, TILE_VOID, DUNGEON_WIDTH, DUNGEON_HEIGHT,
    BSP_MIN_LEAF, BSP_MAX_DEPTH, MIN_ROOM_SIZE, MAX_ROOM_SIZE,
    CORRIDOR_WIDTH, MIN_ROOMS, MAX_ROOMS
)


class Room:
    def __init__(self, tx, ty, tw, th, room_type="battle"):
        self.tx = tx
        self.ty = ty
        self.tw = tw
        self.th = th
        self.room_type = room_type
        self.connected_rooms = []
        self.doors = []
        self.cleared = False
        self.explored = False
        self.enemies_spawned = False
        self.locked = False

    @property
    def center_tx(self):
        return self.tx + self.tw // 2

    @property
    def center_ty(self):
        return self.ty + self.th // 2

    @property
    def center_px(self):
        return self.center_tx * TILE_SIZE + TILE_SIZE // 2

    @property
    def center_py(self):
        return self.center_ty * TILE_SIZE + TILE_SIZE // 2

    def contains_tile(self, tx, ty):
        return (self.tx <= tx < self.tx + self.tw and
                self.ty <= ty < self.ty + self.th)

    def distance_to(self, other):
        dx = self.center_tx - other.center_tx
        dy = self.center_ty - other.center_ty
        return math.sqrt(dx * dx + dy * dy)


class BSPNode:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.left = None
        self.right = None
        self.room = None

    @property
    def is_leaf(self):
        return self.left is None and self.right is None


class DungeonFloor:
    def __init__(self, floor_number, seed=None):
        self.floor_number = floor_number
        self.seed = seed if seed is not None else random.randint(0, 999999999)
        self.tile_map = []
        self.rooms = []
        self.map_width = DUNGEON_WIDTH
        self.map_height = DUNGEON_HEIGHT
        self.entrance_room = None
        self.boss_room = None
        self.stairs_pos = None
        self._generate()

    def _generate(self):
        state = random.getstate()
        random.seed(self.seed)
        try:
            self._do_generate()
        finally:
            random.setstate(state)

    def _do_generate(self):
        for attempt in range(10):
            self.tile_map = [[TILE_WALL] * self.map_width for _ in range(self.map_height)]
            self.rooms = []

            root = BSPNode(1, 1, self.map_width - 2, self.map_height - 2)
            self._split(root, 0)

            leaves = []
            self._collect_leaves(root, leaves)

            for leaf in leaves:
                room = self._create_room_in_leaf(leaf)
                if room:
                    leaf.room = room
                    self.rooms.append(room)

            if len(self.rooms) < MIN_ROOMS:
                continue

            for room in self.rooms:
                self._carve_room(room)

            self._connect_bsp(root)

            if self._validate_connectivity():
                self._assign_room_types()
                self._place_doors()
                break

    def _split(self, node, depth):
        if depth >= BSP_MAX_DEPTH:
            return
        if node.w < BSP_MIN_LEAF * 2 and node.h < BSP_MIN_LEAF * 2:
            return

        can_split_h = node.h >= BSP_MIN_LEAF * 2
        can_split_v = node.w >= BSP_MIN_LEAF * 2

        if not can_split_h and not can_split_v:
            return

        if can_split_h and can_split_v:
            split_horizontal = random.random() < 0.5
        elif can_split_h:
            split_horizontal = True
        else:
            split_horizontal = False

        if split_horizontal:
            split_pos = random.randint(BSP_MIN_LEAF, node.h - BSP_MIN_LEAF)
            node.left = BSPNode(node.x, node.y, node.w, split_pos)
            node.right = BSPNode(node.x, node.y + split_pos, node.w, node.h - split_pos)
        else:
            split_pos = random.randint(BSP_MIN_LEAF, node.w - BSP_MIN_LEAF)
            node.left = BSPNode(node.x, node.y, split_pos, node.h)
            node.right = BSPNode(node.x + split_pos, node.y, node.w - split_pos, node.h)

        self._split(node.left, depth + 1)
        self._split(node.right, depth + 1)

    def _collect_leaves(self, node, leaves):
        if node is None:
            return
        if node.is_leaf:
            leaves.append(node)
        else:
            self._collect_leaves(node.left, leaves)
            self._collect_leaves(node.right, leaves)

    def _create_room_in_leaf(self, leaf):
        max_w = min(MAX_ROOM_SIZE, leaf.w - 4)
        max_h = min(MAX_ROOM_SIZE, leaf.h - 4)
        if max_w < MIN_ROOM_SIZE or max_h < MIN_ROOM_SIZE:
            return None

        w = random.randint(MIN_ROOM_SIZE, max_w)
        h = random.randint(MIN_ROOM_SIZE, max_h)
        x = leaf.x + random.randint(2, leaf.w - w - 2)
        y = leaf.y + random.randint(2, leaf.h - h - 2)
        return Room(x, y, w, h)

    def _carve_room(self, room):
        for ty in range(room.ty, room.ty + room.th):
            for tx in range(room.tx, room.tx + room.tw):
                if 0 <= ty < self.map_height and 0 <= tx < self.map_width:
                    self.tile_map[ty][tx] = TILE_FLOOR

    def _connect_bsp(self, node):
        if node is None or node.is_leaf:
            return
        self._connect_bsp(node.left)
        self._connect_bsp(node.right)

        left_rooms = []
        self._collect_rooms(node.left, left_rooms)
        right_rooms = []
        self._collect_rooms(node.right, right_rooms)

        if not left_rooms or not right_rooms:
            return

        best_dist = float('inf')
        best_pair = None
        for lr in left_rooms:
            for rr in right_rooms:
                d = lr.distance_to(rr)
                if d < best_dist:
                    best_dist = d
                    best_pair = (lr, rr)

        if best_pair:
            r1, r2 = best_pair
            self._carve_corridor(r1.center_tx, r1.center_ty, r2.center_tx, r2.center_ty)
            r1.connected_rooms.append(r2)
            r2.connected_rooms.append(r1)

    def _collect_rooms(self, node, rooms):
        if node is None:
            return
        if node.is_leaf and node.room:
            rooms.append(node.room)
        else:
            self._collect_rooms(node.left, rooms)
            self._collect_rooms(node.right, rooms)

    def _carve_corridor(self, x1, y1, x2, y2):
        hw = CORRIDOR_WIDTH // 2
        if random.random() < 0.5:
            for tx in range(min(x1, x2), max(x1, x2) + 1):
                for dy in range(-hw, hw + 1):
                    ty = y1 + dy
                    if 0 <= ty < self.map_height and 0 <= tx < self.map_width:
                        self.tile_map[ty][tx] = TILE_FLOOR
            for ty in range(min(y1, y2), max(y1, y2) + 1):
                for dx in range(-hw, hw + 1):
                    tx = x2 + dx
                    if 0 <= ty < self.map_height and 0 <= tx < self.map_width:
                        self.tile_map[ty][tx] = TILE_FLOOR
        else:
            for ty in range(min(y1, y2), max(y1, y2) + 1):
                for dx in range(-hw, hw + 1):
                    tx = x1 + dx
                    if 0 <= ty < self.map_height and 0 <= tx < self.map_width:
                        self.tile_map[ty][tx] = TILE_FLOOR
            for tx in range(min(x1, x2), max(x1, x2) + 1):
                for dy in range(-hw, hw + 1):
                    ty = y2 + dy
                    if 0 <= ty < self.map_height and 0 <= tx < self.map_width:
                        self.tile_map[ty][tx] = TILE_FLOOR

    def _validate_connectivity(self):
        if len(self.rooms) < 2:
            return False
        visited = set()
        queue = [self.rooms[0]]
        visited.add(id(self.rooms[0]))
        while queue:
            room = queue.pop(0)
            for neighbor in room.connected_rooms:
                if id(neighbor) not in visited:
                    visited.add(id(neighbor))
                    queue.append(neighbor)
        return len(visited) == len(self.rooms)

    def _assign_room_types(self):
        center_x = self.map_width // 2
        center_y = self.map_height // 2

        best_entrance = None
        best_entrance_dist = float('inf')
        for room in self.rooms:
            dx = room.center_tx - center_x
            dy = room.center_ty - center_y
            d = math.sqrt(dx * dx + dy * dy)
            if d < best_entrance_dist:
                best_entrance_dist = d
                best_entrance = room

        self.entrance_room = best_entrance
        self.entrance_room.room_type = "entrance"
        self.entrance_room.explored = True
        self.entrance_room.cleared = True

        best_boss = None
        best_boss_dist = 0
        for room in self.rooms:
            if room is self.entrance_room:
                continue
            d = room.distance_to(self.entrance_room)
            if d > best_boss_dist:
                best_boss_dist = d
                best_boss = room

        self.boss_room = best_boss
        self.boss_room.room_type = "boss"

        remaining = [r for r in self.rooms if r is not self.entrance_room and r is not self.boss_room]
        random.shuffle(remaining)
        treasure_count = max(1, len(remaining) // 4)
        for i, room in enumerate(remaining):
            if i < treasure_count:
                room.room_type = "treasure"
            else:
                room.room_type = "battle"

    def _place_doors(self):
        for room in self.rooms:
            if room.room_type == "entrance":
                continue
            for ty in range(room.ty, room.ty + room.th):
                for tx in range(room.tx, room.tx + room.tw):
                    if self._is_door_candidate(room, tx, ty):
                        self.tile_map[ty][tx] = TILE_DOOR
                        room.doors.append((tx, ty))

    def _is_door_candidate(self, room, tx, ty):
        on_edge = (tx == room.tx or tx == room.tx + room.tw - 1 or
                   ty == room.ty or ty == room.ty + room.th - 1)
        if not on_edge:
            return False

        corridor_neighbor = False
        for dtx, dty in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ntx, nty = tx + dtx, ty + dty
            if 0 <= ntx < self.map_width and 0 <= nty < self.map_height:
                if not room.contains_tile(ntx, nty) and self.tile_map[nty][ntx] == TILE_FLOOR:
                    corridor_neighbor = True
                    break

        return corridor_neighbor

    def is_solid(self, px, py):
        tx = int(px // TILE_SIZE)
        ty = int(py // TILE_SIZE)
        if tx < 0 or ty < 0 or tx >= self.map_width or ty >= self.map_height:
            return True
        tile = self.tile_map[ty][tx]
        return tile in (TILE_WALL, TILE_VOID, TILE_DOOR_LOCKED)

    def resolve_collision(self, x, y, radius):
        cx = int(x // TILE_SIZE)
        cy = int(y // TILE_SIZE)
        new_x, new_y = x, y

        for ty in range(cy - 2, cy + 3):
            for tx in range(cx - 2, cx + 3):
                if tx < 0 or ty < 0 or tx >= self.map_width or ty >= self.map_height:
                    tile_left = tx * TILE_SIZE
                    tile_top = ty * TILE_SIZE
                    tile_right = tile_left + TILE_SIZE
                    tile_bottom = tile_top + TILE_SIZE
                elif self.tile_map[ty][tx] in (TILE_WALL, TILE_VOID, TILE_DOOR_LOCKED):
                    tile_left = tx * TILE_SIZE
                    tile_top = ty * TILE_SIZE
                    tile_right = tile_left + TILE_SIZE
                    tile_bottom = tile_top + TILE_SIZE
                else:
                    continue

                closest_x = max(tile_left, min(new_x, tile_right))
                closest_y = max(tile_top, min(new_y, tile_bottom))
                dx = new_x - closest_x
                dy = new_y - closest_y
                dist_sq = dx * dx + dy * dy

                if dist_sq < radius * radius and dist_sq > 0:
                    dist = math.sqrt(dist_sq)
                    overlap = radius - dist
                    new_x += (dx / dist) * overlap
                    new_y += (dy / dist) * overlap
                elif dist_sq == 0:
                    tile_cx = (tile_left + tile_right) / 2
                    tile_cy = (tile_top + tile_bottom) / 2
                    push_dx = new_x - tile_cx
                    push_dy = new_y - tile_cy
                    push_dist = math.sqrt(push_dx * push_dx + push_dy * push_dy)
                    if push_dist > 0:
                        new_x += (push_dx / push_dist) * radius
                        new_y += (push_dy / push_dist) * radius
                    else:
                        new_y -= radius
        return new_x, new_y

    def line_of_sight(self, x1, y1, x2, y2):
        tx1 = int(x1 // TILE_SIZE)
        ty1 = int(y1 // TILE_SIZE)
        tx2 = int(x2 // TILE_SIZE)
        ty2 = int(y2 // TILE_SIZE)

        dx = abs(tx2 - tx1)
        dy = abs(ty2 - ty1)
        sx = 1 if tx1 < tx2 else -1
        sy = 1 if ty1 < ty2 else -1
        err = dx - dy

        while True:
            if tx1 == tx2 and ty1 == ty2:
                return True
            if 0 <= tx1 < self.map_width and 0 <= ty1 < self.map_height:
                if self.tile_map[ty1][tx1] in (TILE_WALL, TILE_DOOR_LOCKED):
                    return False
            else:
                return False
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                tx1 += sx
            if e2 < dx:
                err += dx
                ty1 += sy
        return True

    def get_room_at(self, px, py):
        tx = int(px // TILE_SIZE)
        ty = int(py // TILE_SIZE)
        for room in self.rooms:
            if room.contains_tile(tx, ty):
                return room
        return None

    def lock_room(self, room):
        room.locked = True
        for dx, dy in room.doors:
            self.tile_map[dy][dx] = TILE_DOOR_LOCKED

    def unlock_room(self, room):
        room.locked = False
        for dx, dy in room.doors:
            self.tile_map[dy][dx] = TILE_DOOR

    def place_stairs(self, room):
        tx = room.center_tx
        ty = room.center_ty
        self.tile_map[ty][tx] = TILE_STAIRS
        self.stairs_pos = (tx * TILE_SIZE + TILE_SIZE // 2, ty * TILE_SIZE + TILE_SIZE // 2)
