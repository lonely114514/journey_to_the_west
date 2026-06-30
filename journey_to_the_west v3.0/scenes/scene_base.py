import pygame
from pytmx.util_pygame import load_pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT
from entities import Player, Elder, God

_tmx_cache = {}


class Scene:
    def __init__(self, game):
        self.game = game
        self.tmx_data = None
        self.map_surface = None
        self.map_width = 0
        self.map_height = 0
        self.camera_x = 0
        self.camera_y = 0
        self.player = None
        self.npcs = pygame.sprite.Group()
        self.walls = []
        self.transition_zones = []
        self.transition_cooldown = 0

    def load_tmx(self, tmx_path):
        if tmx_path not in _tmx_cache:
            _tmx_cache[tmx_path] = load_pygame(tmx_path)
        self.tmx_data = _tmx_cache[tmx_path]

    def load_objects_from_tmx(self):
        bounds = pygame.Rect(0, 0, self.map_width, self.map_height)
        for obj in self.tmx_data.objects:
            name = obj.name if obj.name else ""
            if name.startswith("elder"):
                elder = Elder(obj.x, obj.y, elder_type=name)
                elder.map_bounds = bounds
                elder.walk_speed = 0.8
                elder.walls = self.walls
                self.npcs.add(elder)
            elif name == "god":
                god = God(obj.x, obj.y)
                range_half = 120
                god.map_bounds = pygame.Rect(
                    obj.x - range_half, obj.y - range_half,
                    range_half * 2, range_half * 2
                )
                god.walk_speed = 0.6
                god.walls = self.walls
                self.npcs.add(god)

    def _load_walls(self):
        self.walls = []
        for obj_group in self.tmx_data.objectgroups:
            if obj_group.name == "obstacle":
                for obj in obj_group:
                    if hasattr(obj, 'width') and hasattr(obj, 'height') and obj.width and obj.height:
                        self.walls.append(pygame.Rect(obj.x, obj.y, obj.width, obj.height))

    def _find_player_start(self, default_pos):
        for obj in self.tmx_data.objects:
            if obj.name == "sun":
                return (obj.x, obj.y)
        return default_pos

    def _setup_player(self, start_pos, shared_player=None):
        if shared_player is not None:
            self.player = shared_player
            self.player.position = pygame.math.Vector2(start_pos[0], start_pos[1])
            self.player.rect.center = (start_pos[0], start_pos[1])
            self.player.hit_rect.center = self.player.rect.center
        elif self.player is None:
            self.player = Player(start_pos[0], start_pos[1])
        else:
            self.player.position = pygame.math.Vector2(start_pos[0], start_pos[1])
            self.player.rect.center = (start_pos[0], start_pos[1])
            self.player.hit_rect.center = self.player.rect.center

        self.player.map_bounds = pygame.Rect(0, 0, self.map_width, self.map_height)

        self.camera_x = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_y = self.player.rect.centery - SCREEN_HEIGHT // 2
        self.transition_cooldown = 0.5
        self.game.battle_manager.battle_cooldown = 1.5

    def update_camera(self):
        if self.player:
            screen_w = SCREEN_WIDTH
            screen_h = SCREEN_HEIGHT

            target_x = self.player.rect.centerx - screen_w // 2
            target_y = self.player.rect.centery - screen_h // 2

            target_x = max(0, min(target_x, self.map_width - screen_w))
            target_y = max(0, min(target_y, self.map_height - screen_h))

            self.camera_x += (target_x - self.camera_x) * 0.1
            self.camera_y += (target_y - self.camera_y) * 0.1

    def draw(self, surface):
        if self.map_surface:
            draw_x = -int(self.camera_x)
            draw_y = -int(self.camera_y)
            surface.blit(self.map_surface, (draw_x, draw_y))

        for npc in self.npcs:
            npc_draw_rect = npc.rect.copy()
            npc_draw_rect.x -= int(self.camera_x)
            npc_draw_rect.y -= int(self.camera_y)
            surface.blit(npc.image, npc_draw_rect)

        if self.player:
            player_draw_rect = self.player.rect.copy()
            player_draw_rect.x -= int(self.camera_x)
            player_draw_rect.y -= int(self.camera_y)
            surface.blit(self.player.image, player_draw_rect)

    def handle_event(self, event):
        pass

    def update(self, dt):
        if self.transition_cooldown > 0:
            self.transition_cooldown -= dt
        self.update_camera()
        self.npcs.update(dt)

    def dialog_box_visible(self):
        return self.game.dialog_box.is_visible
