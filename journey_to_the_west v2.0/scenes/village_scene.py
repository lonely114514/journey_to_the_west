import pygame
from config import SCENES
from utils import load_image
from scenes.scene_base import Scene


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
        self._load_walls()

        player_start = (2706, 560)
        player_start = self._find_player_start(player_start)

        self._setup_player(player_start)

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
                    if npc.npc_type.startswith("elder"):
                        dialog = dialog + [f"{npc.name}说：去雷音寺看看吧，那里有你要找的东西！"]
                        self.game.dialog_box.show_choice(
                            dialog, npc.name,
                            ["前往雷音寺", "拒绝"],
                            lambda choice: self.game.change_scene("temple") if choice == 0 else None
                        )
                    else:
                        self.game.dialog_box.show(dialog, npc.name)
                break

    def update(self, dt):
        super().update(dt)
        if self.player and not self.dialog_box_visible():
            self.player.update(dt)
            self.player.move(self.walls)
