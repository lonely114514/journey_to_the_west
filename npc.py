import pygame
import os
import random
from settings import *
from utils import load_image

_sprite_cache = {}


class NPC(pygame.sprite.Sprite):
    def __init__(self, x, y, npc_type, name="NPC", dialog=None):
        super().__init__()
        self.position = pygame.math.Vector2(x, y)
        self.npc_type = npc_type
        self.name = name
        self.dialog = dialog or ["你好，旅行者！"]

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

    def _load_cattle_sprites(self):
        sprites = {"idle": [], "attack": []}
        cattle_dir = os.path.join(IMG_DIR, "cattle")

        idle_dir = os.path.join(cattle_dir, "look")
        if os.path.exists(idle_dir):
            files = sorted(os.listdir(idle_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                if "-01" not in filename:
                    continue
                filepath = os.path.join(idle_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    sprites["idle"].append(image)

        attack_dir = os.path.join(cattle_dir, "fight")
        if os.path.exists(attack_dir):
            files = sorted(os.listdir(attack_dir))
            for filename in files:
                if not filename.endswith(('.tga', '.png', '.jpg', '.bmp')):
                    continue
                if "-01" not in filename:
                    continue
                filepath = os.path.join(attack_dir, filename)
                image = self._load_tga_with_transparency(filepath)
                if image:
                    sprites["attack"].append(image)

        return sprites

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

    def get_current_image(self):
        if self.direction in self.sprites:
            frames = self.sprites[self.direction]
            if frames:
                return frames[self.current_frame % len(frames)]
        surf = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        surf.fill((0, 200, 0, 180))
        return surf

    def update(self, dt):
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

        self.image = self.get_current_image()

    def _move(self, direction, dt):
        dx, dy = 0, 0
        if direction == "down":
            dy = self.walk_speed
        elif direction == "up":
            dy = -self.walk_speed
        elif direction == "left":
            dx = -self.walk_speed
        elif direction == "right":
            dx = self.walk_speed

        new_x = self.position.x + dx
        new_y = self.position.y + dy

        if self.map_bounds:
            new_x = max(self.map_bounds.left + PLAYER_SIZE[0] // 2,
                        min(new_x, self.map_bounds.right - PLAYER_SIZE[0] // 2))
            new_y = max(self.map_bounds.top + PLAYER_SIZE[1] // 2,
                        min(new_y, self.map_bounds.bottom - PLAYER_SIZE[1] // 2))

        self.position.x = new_x
        self.position.y = new_y
        self.rect.center = self.position

    def interact(self):
        return self.dialog

    def start_dialog(self):
        self.is_talking = True

    def end_dialog(self):
        self.is_talking = False
        self.talk_cooldown = 1.0

    def can_talk(self):
        return not self.is_talking and self.talk_cooldown <= 0


class Elder(NPC):
    def __init__(self, x, y, elder_type="elder1", name="长老", dialog=None):
        default_dialog = [
            "欢迎来到西游记的世界！",
            "你是来取经的吗？",
            "前方有危险，请小心！"
        ]
        super().__init__(x, y, elder_type, name, dialog or default_dialog)

    def update(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            frames = self.sprites.get("down", [])
            if frames:
                self.current_frame = (self.current_frame + 1) % len(frames)
        self.image = self.get_current_image()

    def get_current_image(self):
        frames = self.sprites.get("down", [])
        if frames:
            return frames[self.current_frame % len(frames)]
        surf = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        surf.fill((0, 200, 0, 180))
        return surf


class God(NPC):
    def __init__(self, x, y, name="神仙", dialog=None):
        default_dialog = [
            "吾乃天界神仙，特来助你一臂之力。",
            "前方有妖怪出没，需要小心。",
            "祝你一路顺风！"
        ]
        super().__init__(x, y, "god", name, dialog or default_dialog)

    _opposite = {"down": "up", "up": "down", "left": "right", "right": "left"}

    def _move(self, direction, dt):
        dx, dy = 0, 0
        if direction == "down":
            dy = self.walk_speed
        elif direction == "up":
            dy = -self.walk_speed
        elif direction == "left":
            dx = -self.walk_speed
        elif direction == "right":
            dx = self.walk_speed

        new_x = self.position.x + dx
        new_y = self.position.y + dy

        if self.map_bounds:
            half_w = PLAYER_SIZE[0] // 2
            half_h = PLAYER_SIZE[1] // 2
            hit = False
            if new_x < self.map_bounds.left + half_w or new_x > self.map_bounds.right - half_w:
                hit = True
                new_x = self.position.x
            if new_y < self.map_bounds.top + half_h or new_y > self.map_bounds.bottom - half_h:
                hit = True
                new_y = self.position.y
            if hit:
                self.direction = self._opposite.get(self.direction, self.direction)

        self.position.x = new_x
        self.position.y = new_y
        self.rect.center = self.position


class CattleDemon(NPC):
    def __init__(self, x, y, name="牛魔王", dialog=None):
        default_dialog = [
            "哈哈哈，我是牛魔王！",
            "想从这里过去，先过我这关！",
            "来吧，让我看看你的本事！"
        ]
        self.is_enemy = True
        self.hp = ENEMY_HP
        self.attack = ENEMY_ATTACK
        self.is_attacking = False
        self.attack_frame = 0
        super().__init__(x, y, "cattle", name, dialog or default_dialog)

    def play_attack_anim(self):
        self.is_attacking = True
        self.attack_frame = 0

    def update(self, dt):
        if self.is_attacking:
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                self.attack_frame += 1
                frames = self.sprites.get("attack", [])
                if frames and self.attack_frame >= len(frames):
                    self.is_attacking = False
                    self.attack_frame = 0
        else:
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                frames = self.sprites.get("idle", [])
                if frames:
                    self.current_frame = (self.current_frame + 1) % len(frames)
        self.image = self.get_current_image()

    def get_current_image(self):
        if self.is_attacking:
            frames = self.sprites.get("attack", [])
            if frames:
                return frames[self.attack_frame % len(frames)]
        else:
            frames = self.sprites.get("idle", [])
            if frames:
                return frames[self.current_frame % len(frames)]
        surf = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        surf.fill((0, 200, 0, 180))
        return surf