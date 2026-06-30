import pygame
from config import PLAYER_SIZE, PLAYER_SPRITES, PLAYER_SPEED, PLAYER_HP, PLAYER_MP, PLAYER_ATTACK, ANIMATION_SPEED
from utils import load_image

_player_sprite_cache = None


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.position = pygame.math.Vector2(x, y)
        self.velocity = pygame.math.Vector2(0, 0)
        self.direction = "down"

        global _player_sprite_cache
        if _player_sprite_cache is None:
            _player_sprite_cache = self._load_all_sprites()
        self.sprites = _player_sprite_cache

        self.current_frame = 0
        self.animation_timer = 0

        self.image = self.get_current_image()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.hit_rect = pygame.Rect(0, 0, 32, 32)
        self.hit_rect.center = self.rect.center

        self.is_moving = False
        self.is_running = False
        self.speed_multiplier = 1.0

        self.hp = PLAYER_HP
        self.max_hp = PLAYER_HP
        self.mp = PLAYER_MP
        self.max_mp = PLAYER_MP
        self.attack = PLAYER_ATTACK
        self.level = 1
        self.exp = 0
        self.map_bounds = None
        self.gold = 0
        self.hp_potion = 0
        self.mp_potion = 0

    def _load_all_sprites(self):
        sprites = {}
        for direction, files in PLAYER_SPRITES.items():
            sprites[direction] = []
            for file in files:
                image = load_image(file)
                if image:
                    image = image.convert_alpha()
                    r, g, b, a = image.get_at((0, 0))
                    if a == 255:
                        image.set_colorkey((r, g, b))
                    image = pygame.transform.scale(image, PLAYER_SIZE)
                    sprites[direction].append(image)
        return sprites

    def get_current_image(self):
        if self.direction in self.sprites:
            frames = self.sprites[self.direction]
            if frames:
                return frames[self.current_frame % len(frames)]
        return pygame.Surface(PLAYER_SIZE)

    def update(self, dt):
        if self.is_moving:
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                self.current_frame += 1
        else:
            self.current_frame = 0
            self.animation_timer = 0

        self.image = self.get_current_image()

    def handle_input(self, keys):
        self.velocity = pygame.math.Vector2(0, 0)
        self.is_moving = False
        
        current_speed = PLAYER_SPEED * self.speed_multiplier

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity.x = -current_speed
            self.direction = "left"
            self.is_moving = True
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity.x = current_speed
            self.direction = "right"
            self.is_moving = True

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.velocity.y = -current_speed
            self.direction = "up"
            self.is_moving = True
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.velocity.y = current_speed
            self.direction = "down"
            self.is_moving = True

        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            self.is_running = True
            self.velocity *= 1.5
        else:
            self.is_running = False

        if self.velocity.x != 0 and self.velocity.y != 0:
            self.velocity *= 0.7071

    def move(self, walls):
        if self.velocity.x == 0 and self.velocity.y == 0:
            return

        new_position = self.position + self.velocity

        if self.map_bounds:
            hw = self.hit_rect.width // 2
            hh = self.hit_rect.height // 2
            new_position.x = max(self.map_bounds.left + hw, min(new_position.x, self.map_bounds.right - hw))
            new_position.y = max(self.map_bounds.top + hh, min(new_position.y, self.map_bounds.bottom - hh))

        currently_stuck = any(self.hit_rect.colliderect(w) for w in walls)

        if currently_stuck:
            test_x = self.hit_rect.copy()
            test_x.centerx = new_position.x
            if not any(test_x.colliderect(w) for w in walls):
                self.position.x = new_position.x

            test_y = self.hit_rect.copy()
            test_y.centery = new_position.y
            if not any(test_y.colliderect(w) for w in walls):
                self.position.y = new_position.y
        else:
            test_x = self.hit_rect.copy()
            test_x.centerx = new_position.x
            x_blocked = any(test_x.colliderect(w) for w in walls)
            if not x_blocked:
                self.position.x = new_position.x

            test_y = self.hit_rect.copy()
            test_y.centerx = self.position.x
            test_y.centery = new_position.y
            y_blocked = any(test_y.colliderect(w) for w in walls)
            if not y_blocked:
                self.position.y = new_position.y

        self.hit_rect.center = self.position
        self.rect.center = self.hit_rect.center

    def draw(self, surface):
        surface.blit(self.image, self.rect)

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0

    def heal(self, amount):
        self.hp += amount
        if self.hp > self.max_hp:
            self.hp = self.max_hp

    def restore_mp(self, amount):
        self.mp += amount
        if self.mp > self.max_mp:
            self.mp = self.max_mp

    def use_hp_potion(self):
        if self.hp_potion > 0:
            self.hp_potion -= 1
            self.heal(50)
            return True
        return False

    def use_mp_potion(self):
        if self.mp_potion > 0:
            self.mp_potion -= 1
            self.restore_mp(50)
            return True
        return False

    def add_gold(self, amount):
        self.gold += amount

    def use_mp(self, amount):
        if self.mp >= amount:
            self.mp -= amount
            return True
        return False

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= 150:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.max_hp = PLAYER_HP + (self.level - 1) * 10
        self.hp = self.max_hp
        self.max_mp = PLAYER_MP + (self.level - 1) * 5
        self.mp = self.max_mp
        self.attack = PLAYER_ATTACK + (self.level - 1) * 10
        self.exp = 0

    def get_status_text(self):
        return f"HP: {self.hp}/{self.max_hp} MP: {self.mp}/{self.max_mp} ATK: {self.attack} Lv:{self.level}"
