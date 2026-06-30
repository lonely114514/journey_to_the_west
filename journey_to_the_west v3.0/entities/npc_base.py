import pygame
import os
import random
from config import IMG_DIR, PLAYER_SIZE, NPC_CONFIGS, ANIMATION_SPEED
from utils import load_image

_sprite_cache = {}


class NPC(pygame.sprite.Sprite):
    can_walk = True
    use_boundary_bounce = False
    has_multiple_states = False

    def __init__(self, x, y, npc_type, name="NPC", dialog=None):
        super().__init__()
        self.position = pygame.math.Vector2(x, y)
        self.npc_type = npc_type
        self.name = name
        self.dialog = dialog or ["你好，旅行者！"]
        self.walls = []

        self.sprites = self.load_sprites()
        self.current_frame = 0
        self.animation_timer = 0
        self.direction = "down"
        self.is_moving = False

        self.image = self.get_current_image()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.is_talking = False
        self.talk_cooldown = 0

        self.move_timer = 0
        self.move_interval = random.uniform(2, 5)
        self.directions = ["down", "left", "up", "right"]

        self.walk_speed = 1.0
        self.is_walking = False
        self.walk_duration = 0
        self.walk_timer = 0
        self.idle_duration = 0
        self.idle_timer = 0
        self.map_bounds = None

    def _load_tga_with_transparency(self, filepath):
        image = load_image(filepath)
        if image:
            image = image.convert_alpha()
            r, g, b, a = image.get_at((0, 0))
            if a == 255:
                image.set_colorkey((r, g, b))
            image = pygame.transform.scale(image, PLAYER_SIZE)
        return image

    def load_sprites(self):
        if self.npc_type in _sprite_cache:
            return _sprite_cache[self.npc_type]

        sprites = {"down": [], "left": [], "up": [], "right": []}

        if self.npc_type.startswith("elder"):
            sprites = self._load_elder_sprites()
        elif self.npc_type == "god":
            sprites = self._load_god_sprites()
        elif self.npc_type == "cattle":
            sprites = self._load_cattle_sprites()
        else:
            config = NPC_CONFIGS.get(self.npc_type)
            if config:
                sprites = self._load_generic_sprites(config["sprite_dir"])

        _sprite_cache[self.npc_type] = sprites
        return sprites

    def _load_elder_sprites(self):
        sprites = {"down": [], "left": [], "up": [], "right": []}
        sprite_dir = os.path.join(IMG_DIR, "elder")
        elder_prefix = self.npc_type

        if os.path.exists(sprite_dir):
            files = sorted(os.listdir(sprite_dir))
            for filename in files:
                if not filename.endswith('.tga'):
                    continue
                if not filename.startswith(elder_prefix):
                    continue
                filepath = os.path.join(sprite_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    sprites["down"].append(image)
        return sprites

    def _load_god_sprites(self):
        sprites = {"down": [], "left": [], "up": [], "right": []}
        sprite_dir = os.path.join(IMG_DIR, "god")

        if os.path.exists(sprite_dir):
            files = sorted(os.listdir(sprite_dir))
            for filename in files:
                if not filename.endswith('.tga'):
                    continue
                if filename == "1703-f9cc9fcf-00000.tga":
                    continue
                parts = filename.split('-')
                if len(parts) >= 3:
                    code = parts[-1][:2]
                    direction_map = {"00": "down", "01": "left", "02": "up", "03": "right"}
                    if code in direction_map:
                        filepath = os.path.join(sprite_dir, filename)
                        image = self._load_tga_with_transparency(filepath)
                        if image:
                            sprites[direction_map[code]].append(image)
        return sprites

    def _load_cattle_image_cropped(self, filepath):
        image = load_image(filepath)
        if image:
            image = image.convert_alpha()
            bbox = image.get_bounding_rect()
            if bbox.width > 0 and bbox.height > 0:
                image = image.subsurface(bbox).copy()
            image = pygame.transform.scale(image, PLAYER_SIZE)
        return image

    def _load_cattle_sprites(self):
        dir_map = {"00": "down", "01": "left", "02": "up", "03": "right"}
        sprites = {
            "idle": {"down": [], "left": [], "up": [], "right": []},
            "attack": {"down": [], "left": [], "up": [], "right": []},
            "die": {"down": [], "left": [], "up": [], "right": []},
            "walk": {"down": [], "left": [], "up": [], "right": []},
            "run": {"down": [], "left": [], "up": [], "right": []},
            "station": {"down": [], "left": [], "up": [], "right": []},
            "battle_idle": []
        }
        cattle_dir = os.path.join(IMG_DIR, "cattle")

        self._load_cattle_idle(sprites, cattle_dir, dir_map)
        self._load_cattle_battle_idle(sprites, cattle_dir)
        self._load_cattle_attack(sprites, cattle_dir, dir_map)
        self._load_cattle_die(sprites, cattle_dir, dir_map)
        self._load_cattle_walk(sprites, cattle_dir, dir_map)
        self._load_cattle_run(sprites, cattle_dir, dir_map)
        self._load_cattle_station(sprites, cattle_dir, dir_map)

        return sprites

    def _load_cattle_idle(self, sprites, cattle_dir, dir_map):
        idle_dir = os.path.join(cattle_dir, "look")
        if os.path.exists(idle_dir):
            files = sorted(os.listdir(idle_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                parts = filename.split("-")
                if len(parts) < 2:
                    continue
                dir_code = parts[-1][:2]
                if dir_code not in dir_map:
                    continue
                filepath = os.path.join(idle_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    sprites["idle"][dir_map[dir_code]].append(image)

    def _load_cattle_battle_idle(self, sprites, cattle_dir):
        battle_idle_dir = os.path.join(cattle_dir, "look")
        if os.path.exists(battle_idle_dir):
            files = sorted(os.listdir(battle_idle_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                if not filename.startswith("2193") or "-01" not in filename:
                    continue
                filepath = os.path.join(battle_idle_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    sprites["battle_idle"].append(image)

    def _load_cattle_attack(self, sprites, cattle_dir, dir_map):
        attack_dir = os.path.join(cattle_dir, "fight")
        if os.path.exists(attack_dir):
            files = sorted(os.listdir(attack_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                parts = filename.split("-")
                if len(parts) < 2:
                    continue
                dir_code = parts[-1][:2]
                if dir_code not in dir_map:
                    continue
                filepath = os.path.join(attack_dir, filename)
                image = self._load_cattle_image_cropped(filepath)
                if image:
                    sprites["attack"][dir_map[dir_code]].append(image)

    def _load_cattle_die(self, sprites, cattle_dir, dir_map):
        die_dir = os.path.join(cattle_dir, "die")
        if os.path.exists(die_dir):
            files = sorted(os.listdir(die_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                parts = filename.split("-")
                if len(parts) < 2:
                    continue
                dir_code = parts[-1][:2]
                if dir_code not in dir_map:
                    continue
                filepath = os.path.join(die_dir, filename)
                image = self._load_cattle_image_cropped(filepath)
                if image:
                    sprites["die"][dir_map[dir_code]].append(image)

    def _load_cattle_run(self, sprites, cattle_dir, dir_map):
        run_dir = os.path.join(cattle_dir, "run")
        if os.path.exists(run_dir):
            files = sorted(os.listdir(run_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                parts = filename.split("-")
                if len(parts) < 2:
                    continue
                dir_code = parts[-1][:2]
                if dir_code not in dir_map:
                    continue
                filepath = os.path.join(run_dir, filename)
                image = self._load_cattle_image_cropped(filepath)
                if image:
                    sprites["run"][dir_map[dir_code]].append(image)

    def _load_cattle_station(self, sprites, cattle_dir, dir_map):
        station_dir = os.path.join(cattle_dir, "station")
        if os.path.exists(station_dir):
            files = sorted(os.listdir(station_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                parts = filename.split("-")
                if len(parts) < 2:
                    continue
                dir_code = parts[-1][:2]
                if dir_code not in dir_map:
                    continue
                filepath = os.path.join(station_dir, filename)
                image = self._load_cattle_image_cropped(filepath)
                if image:
                    sprites["station"][dir_map[dir_code]].append(image)

    def _load_cattle_walk(self, sprites, cattle_dir, dir_map):
        walk_dir = os.path.join(cattle_dir, "walk1")
        if os.path.exists(walk_dir):
            files = sorted(os.listdir(walk_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                parts = filename.split("-")
                if len(parts) < 2:
                    continue
                dir_code = parts[-1][:2]
                if dir_code not in dir_map:
                    continue
                filepath = os.path.join(walk_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    sprites["walk"][dir_map[dir_code]].append(image)

    def _load_generic_sprites(self, sprite_dir):
        sprites = {"down": [], "left": [], "up": [], "right": []}
        if os.path.exists(sprite_dir):
            files = sorted(os.listdir(sprite_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                filepath = os.path.join(sprite_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    prefix = filename[:2]
                    direction_map = {"00": "down", "01": "left", "02": "up", "03": "right"}
                    if prefix in direction_map:
                        sprites[direction_map[prefix]].append(image)
        return sprites

    def get_animation_frames(self, direction=None):
        if direction is None:
            direction = self.direction
        return self.sprites.get(direction, [])

    def get_current_image(self):
        frames = self.get_animation_frames()
        if frames:
            return frames[self.current_frame % len(frames)]
        surf = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        surf.fill((0, 200, 0, 180))
        return surf

    def update(self, dt):
        if self.has_multiple_states:
            self._update_state(dt)
        elif self.can_walk:
            self._update_walking(dt)
        else:
            self._update_animation_only(dt)
        self.image = self.get_current_image()

    def _update_state(self, dt):
        pass

    def _update_walking(self, dt):
        if self.is_walking:
            self.walk_timer += dt
            if self.walk_timer >= self.walk_duration:
                self.is_walking = False
                self.walk_timer = 0
                self.idle_duration = random.uniform(1.0, 3.0)
                self.idle_timer = 0
                self.current_frame = 0
        else:
            self.idle_timer += dt
            if self.idle_timer >= self.idle_duration:
                self.is_walking = True
                self.walk_timer = 0
                self.walk_duration = random.uniform(1.0, 3.0)
                self.direction = random.choice(self.directions)

        if self.is_walking:
            self._move(self.direction, dt)
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                self.current_frame += 1
        else:
            self.animation_timer = 0
            self.current_frame = 0

    def _update_animation_only(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            frames = self.get_animation_frames()
            if frames:
                self.current_frame = (self.current_frame + 1) % len(frames)

    def _move(self, direction, dt):
        dx, dy = self._get_velocity(direction)
        new_x = self.position.x + dx
        new_y = self.position.y + dy

        if self.map_bounds:
            new_x, new_y = self._clamp_to_bounds(new_x, new_y)

        new_x, new_y = self._check_wall_collision(new_x, new_y, dx, dy)

        if self.use_boundary_bounce:
            new_x, new_y = self._handle_boundary(new_x, new_y, dx, dy)

        self.position.x = new_x
        self.position.y = new_y
        self.rect.center = self.position

    def _get_velocity(self, direction):
        dx, dy = 0, 0
        if direction == "down":
            dy = self.walk_speed
        elif direction == "up":
            dy = -self.walk_speed
        elif direction == "left":
            dx = -self.walk_speed
        elif direction == "right":
            dx = self.walk_speed
        return dx, dy

    def _clamp_to_bounds(self, new_x, new_y):
        new_x = max(self.map_bounds.left + PLAYER_SIZE[0] // 2,
                    min(new_x, self.map_bounds.right - PLAYER_SIZE[0] // 2))
        new_y = max(self.map_bounds.top + PLAYER_SIZE[1] // 2,
                    min(new_y, self.map_bounds.bottom - PLAYER_SIZE[1] // 2))
        return new_x, new_y

    def _check_wall_collision(self, new_x, new_y, dx, dy):
        if not self.walls:
            return new_x, new_y
        test_rect = pygame.Rect(0, 0, PLAYER_SIZE[0], PLAYER_SIZE[1])
        test_rect.center = (new_x, new_y)
        for wall in self.walls:
            if test_rect.colliderect(wall):
                if dx > 0:
                    new_x = wall.left - PLAYER_SIZE[0] // 2
                elif dx < 0:
                    new_x = wall.right + PLAYER_SIZE[0] // 2
                if dy > 0:
                    new_y = wall.top - PLAYER_SIZE[1] // 2
                elif dy < 0:
                    new_y = wall.bottom + PLAYER_SIZE[1] // 2
        return new_x, new_y

    def _handle_boundary(self, new_x, new_y, dx, dy):
        return new_x, new_y

    def interact(self):
        return random.sample(self.dialog, min(3, len(self.dialog)))

    def start_dialog(self):
        self.is_talking = True

    def end_dialog(self):
        self.is_talking = False
        self.talk_cooldown = 1.0

    def can_talk(self):
        return not self.is_talking and self.talk_cooldown <= 0
