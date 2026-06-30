import pygame
from config import SCENES
from utils import load_image
from scenes.scene_base import Scene
from entities import CattleDemon


class TempleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.scene_name = "temple"
        self.background_image = None
        self.enemies = pygame.sprite.Group()
        self.dialog_cooldown = 0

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

    def enter(self, shared_player=None):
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
        self._load_walls()

        player_start = (686, 1032)
        player_start = self._find_player_start(player_start)

        self._setup_player(player_start, shared_player)
        
        if self.player:
            self.player.speed_multiplier = 0.5

        bounds = pygame.Rect(0, 0, self.map_width, self.map_height)

        for obj_group in self.tmx_data.objectgroups:
            if obj_group.name == "monster":
                for obj in obj_group:
                    if hasattr(obj, 'width') and hasattr(obj, 'height') and obj.width and obj.height:
                        is_boss = getattr(obj, 'type', '') == 'boss'
                        enemy = CattleDemon(obj.x, obj.y, is_boss=is_boss)
                        enemy.map_bounds = bounds
                        enemy.walk_speed = 0.5
                        enemy.walls = self.walls
                        self.enemies.add(enemy)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                if self.dialog_cooldown <= 0:
                    self.check_npc_interaction()

    def check_npc_interaction(self):
        for npc in self.npcs:
            distance = self.player.position.distance_to(npc.position)
            if distance < 100:
                dialog = npc.interact()
                if dialog:
                    if npc.name == "神仙":
                        dialog = dialog + ["神仙说：此地不宜久留，回长安城吧！"]
                        self.game.dialog_box.show_choice(
                            dialog, npc.name,
                            ["返回长安城", "拒绝"],
                            lambda choice: self._go_to_village() if choice == 0 else self._set_dialog_cooldown()
                        )
                    else:
                        self.game.dialog_box.show(dialog, npc.name)
                break

    def _set_dialog_cooldown(self):
        self.dialog_cooldown = 1.0

    def _go_to_village(self):
        self.game.pending_scene_change = "village"

    def update(self, dt):
        super().update(dt)
        if self.dialog_cooldown > 0:
            self.dialog_cooldown -= dt

        if self.game.battle_manager.battle_active:
            return

        if self.player and not self.dialog_box_visible():
            self.player.update(dt)
            self.player.move(self.walls)

        self.enemies.update(dt)

        if not self.dialog_box_visible():
            if self.game.battle_manager.battle_cooldown <= 0:
                for enemy in self.enemies:
                    distance = self.player.position.distance_to(enemy.position)
                    if distance < 80:
                        self.game.pending_battle = enemy
                        break
