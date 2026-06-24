import pygame
import os
from pytmx.util_pygame import load_pygame
from settings import *
from utils import load_image
from player import Player
from npc import Elder, God, CattleDemon

# TMX数据缓存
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
                self.npcs.add(elder)
            elif name == "god":
                god = God(obj.x, obj.y)
                range_half = 120
                god.map_bounds = pygame.Rect(
                    obj.x - range_half, obj.y - range_half,
                    range_half * 2, range_half * 2
                )
                god.walk_speed = 0.6
                self.npcs.add(god)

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


class VillageScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.scene_name = "village"
        self.background_image = None

    def enter(self):
        self.npcs.empty()

        tmx_path = SCENES["village"]["tmx"]
        bg_path = SCENES["village"]["background"]

        if self.background_image is None:
            self.background_image = load_image(bg_path)

        self.load_tmx(tmx_path)

        self.map_width = self.tmx_data.tilewidth * self.tmx_data.width
        self.map_height = self.tmx_data.tileheight * self.tmx_data.height

        if self.map_surface is None:
            self.map_surface = self.background_image.copy() if self.background_image else pygame.Surface(
                (self.map_width, self.map_height))

        self.load_objects_from_tmx()

        self.walls = []
        for obj_group in self.tmx_data.objectgroups:
            if obj_group.name == "obstacle":
                for obj in obj_group:
                    if hasattr(obj, 'width') and hasattr(obj, 'height') and obj.width and obj.height:
                        self.walls.append(pygame.Rect(obj.x, obj.y, obj.width, obj.height))

        player_start = (2706, 560)
        for obj in self.tmx_data.objects:
            if obj.name == "sun":
                player_start = (obj.x, obj.y)
                break

        if self.player is None:
            self.player = Player(player_start[0], player_start[1])
        else:
            self.player.position = pygame.math.Vector2(player_start[0], player_start[1])
            self.player.rect.center = (player_start[0], player_start[1])
            self.player.hit_rect.center = self.player.rect.center
            self.player.hp = PLAYER_HP
            self.player.mp = PLAYER_MP

        self.player.map_bounds = pygame.Rect(0, 0, self.map_width, self.map_height)

        self.transition_zones = [
            {"rect": pygame.Rect(0, 0, 150, self.map_height), "target": "temple"},
            {"rect": pygame.Rect(self.map_width - 150, 0, 150, self.map_height), "target": "temple"},
        ]

        self.camera_x = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_y = self.player.rect.centery - SCREEN_HEIGHT // 2
        self.transition_cooldown = 0.5
        self.game.battle_cooldown = 1.5

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                self.check_npc_interaction()

    def check_npc_interaction(self):
        for npc in self.npcs:
            distance = self.player.position.distance_to(npc.position)
            if distance < 100:
                dialog = npc.interact()
                if dialog:
                    self.game.dialog_box.show(dialog, npc.name)
                break

    def check_transition(self):
        if self.transition_cooldown > 0:
            return None
        for zone in self.transition_zones:
            if self.player.rect.colliderect(zone["rect"]):
                return zone["target"]
        return None

    def update(self, dt):
        super().update(dt)
        if self.player and not self.dialog_box_visible():
            self.player.update(dt)
            self.player.move(self.walls)

        if not self.dialog_box_visible():
            target = self.check_transition()
            if target:
                self.game.change_scene(target)

    def dialog_box_visible(self):
        return self.game.dialog_box.is_visible


class TempleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.scene_name = "temple"
        self.background_image = None
        self.enemies = pygame.sprite.Group()

    def draw(self, surface):
        if self.map_surface:
            draw_x = -int(self.camera_x)
            draw_y = -int(self.camera_y)
            surface.blit(self.map_surface, (draw_x, draw_y))

        for enemy in self.enemies:
            enemy_draw_rect = enemy.rect.copy()
            enemy_draw_rect.x -= int(self.camera_x)
            enemy_draw_rect.y -= int(self.camera_y)
            surface.blit(enemy.image, enemy_draw_rect)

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

    def enter(self):
        self.npcs.empty()
        self.enemies.empty()

        tmx_path = SCENES["temple"]["tmx"]
        bg_path = SCENES["temple"]["background"]

        if self.background_image is None:
            self.background_image = load_image(bg_path)

        self.load_tmx(tmx_path)

        self.map_width = self.tmx_data.tilewidth * self.tmx_data.width
        self.map_height = self.tmx_data.tileheight * self.tmx_data.height

        if self.map_surface is None:
            self.map_surface = self.background_image.copy() if self.background_image else pygame.Surface(
                (self.map_width, self.map_height))

        self.load_objects_from_tmx()

        self.walls = []
        for obj_group in self.tmx_data.objectgroups:
            if obj_group.name == "obstacle":
                for obj in obj_group:
                    if hasattr(obj, 'width') and hasattr(obj, 'height') and obj.width and obj.height:
                        self.walls.append(pygame.Rect(obj.x, obj.y, obj.width, obj.height))

        player_start = (686, 1032)
        for obj in self.tmx_data.objects:
            if obj.name == "sun":
                player_start = (obj.x, obj.y)
                break

        if self.player is None:
            self.player = Player(player_start[0], player_start[1])
        else:
            self.player.position = pygame.math.Vector2(player_start[0], player_start[1])
            self.player.rect.center = (player_start[0], player_start[1])
            self.player.hit_rect.center = self.player.rect.center
            self.player.hp = PLAYER_HP
            self.player.mp = PLAYER_MP

        bounds = pygame.Rect(0, 0, self.map_width, self.map_height)
        self.player.map_bounds = bounds

        for obj_group in self.tmx_data.objectgroups:
            if obj_group.name == "monster":
                for obj in obj_group:
                    if hasattr(obj, 'width') and hasattr(obj, 'height') and obj.width and obj.height:
                        enemy = CattleDemon(obj.x, obj.y)
                        enemy.map_bounds = bounds
                        enemy.walk_speed = 0.5
                        self.enemies.add(enemy)

        self.transition_zones = [
            {"rect": pygame.Rect(0, self.map_height - 100, self.map_width, 100), "target": "village"},
        ]

        self.camera_x = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_y = self.player.rect.centery - SCREEN_HEIGHT // 2
        self.transition_cooldown = 0.5
        self.game.battle_cooldown = 1.5

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                self.check_npc_interaction()
                self.check_enemy_encounter()

    def check_npc_interaction(self):
        for npc in self.npcs:
            distance = self.player.position.distance_to(npc.position)
            if distance < 100:
                dialog = npc.interact()
                if dialog:
                    if npc.name == "神仙":
                        dialog = dialog + ["神仙说：此地不宜久留，回长安城吧！（按回车返回）"]
                        self.game.dialog_box.show(dialog, npc.name)
                        self.game.dialog_box.on_close = lambda: self.game.change_scene("village")
                    else:
                        self.game.dialog_box.show(dialog, npc.name)
                break

    def check_enemy_encounter(self):
        for enemy in self.enemies:
            distance = self.player.position.distance_to(enemy.position)
            if distance < 80:
                self.game.start_battle(enemy)
                break

    def check_transition(self):
        if self.transition_cooldown > 0:
            return None
        for zone in self.transition_zones:
            if self.player.rect.colliderect(zone["rect"]):
                return zone["target"]
        return None

    def update(self, dt):
        super().update(dt)
        if self.player and not self.dialog_box_visible():
            self.player.update(dt)
            self.player.move(self.walls)

        self.enemies.update(dt)

        if not self.dialog_box_visible():
            target = self.check_transition()
            if target:
                self.game.change_scene(target)

            if self.game.battle_cooldown <= 0:
                for enemy in self.enemies:
                    distance = self.player.position.distance_to(enemy.position)
                    if distance < 80:
                        self.game.start_battle(enemy)
                        break

    def dialog_box_visible(self):
        return self.game.dialog_box.is_visible


class SceneManager:
    def __init__(self, game):
        self.game = game
        self.scenes = {}
        self.current_scene = None
        self.current_scene_name = ""

        self.scenes["village"] = VillageScene(game)
        self.scenes["temple"] = TempleScene(game)

    def change_scene(self, scene_name):
        if scene_name in self.scenes:
            self.game.dialog_box.is_visible = False
            self.game.dialog_box.texts = []
            self.game.dialog_box.current_text_index = 0
            self.game.dialog_box.on_close = None
            self.current_scene = self.scenes[scene_name]
            self.current_scene_name = scene_name
            self.current_scene.enter()

    def handle_event(self, event):
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt):
        if self.current_scene:
            self.current_scene.update(dt)

    def draw(self, surface):
        if self.current_scene:
            self.current_scene.draw(surface)