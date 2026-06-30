import pygame
from config import SCENES, VILLAGE_PLAYER_SPEED
from utils import load_image
from scenes.scene_base import Scene


class VillageScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.scene_name = "village"
        self.background_image = None
        self.dialog_cooldown = 0

    def enter(self, shared_player=None):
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

        self._setup_player(player_start, shared_player)
        
        if self.player:
            self.player.speed_multiplier = VILLAGE_PLAYER_SPEED / 6

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                self.check_npc_interaction()

    def check_npc_interaction(self):
        if self.dialog_cooldown > 0:
            return

        for npc in self.npcs:
            distance = self.player.position.distance_to(npc.position)
            if distance < 100:
                dialog = npc.interact()
                if dialog:
                    if npc.npc_type.startswith("elder"):
                        if npc.npc_type == "elder3":
                            dialog = dialog + [f"{npc.name}说：去雷音寺看看吧，那里有你要找的东西！"]
                            self.game.dialog_box.show_choice(
                                dialog, npc.name,
                                ["前往雷音寺", "购买回血丹(1金币)", "拒绝"],
                                lambda choice: self._go_to_temple() if choice == 0 else self.buy_hp_potion() if choice == 1 else self._set_dialog_cooldown()
                            )
                        else:
                            dialog = dialog + [f"{npc.name}说：去雷音寺看看吧，那里有你要找的东西！"]
                            self.game.dialog_box.show_choice(
                                dialog, npc.name,
                                ["前往雷音寺", "拒绝"],
                                lambda choice: self._go_to_temple() if choice == 0 else self._set_dialog_cooldown()
                            )
                    elif npc.npc_type == "god":
                        dialog = dialog + [f"{npc.name}说：我可以卖给你回蓝丹！"]
                        self.game.dialog_box.show_choice(
                            dialog, npc.name,
                            ["购买回蓝丹(1金币)", "拒绝"],
                            lambda choice: self.buy_mp_potion() if choice == 0 else self._set_dialog_cooldown()
                        )
                    else:
                        self.game.dialog_box.show(dialog, npc.name)
                break

    def _go_to_temple(self):
        self.game.pending_scene_change = "temple"

    def _set_dialog_cooldown(self):
        self.dialog_cooldown = 1.0

    def buy_hp_potion(self):
        if self.player.gold >= 1:
            self.player.gold -= 1
            self.player.hp_potion += 1
            self.game.dialog_box.show(["购买了回血丹！"], "商人")
        else:
            self.game.dialog_box.show(["金币不足！"], "商人")

    def buy_mp_potion(self):
        if self.player.gold >= 1:
            self.player.gold -= 1
            self.player.mp_potion += 1
            self.game.dialog_box.show(["购买了回蓝丹！"], "神仙")
        else:
            self.game.dialog_box.show(["金币不足！"], "神仙")

    def update(self, dt):
        super().update(dt)
        if self.dialog_cooldown > 0:
            self.dialog_cooldown -= dt
        if self.player and not self.dialog_box_visible():
            self.player.update(dt)
            self.player.move(self.walls)
