import pygame
import sys
import os
import traceback
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, SOUND_DIR, BLACK, PLAYER_HP, PLAYER_MP, PLAYER_ATTACK
from ui import DialogBox, GameMenu, PauseMenu, HUD
from scenes import SceneManager
from core.save_manager import SaveManager
from core.battle import BattleManager


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.font.init()

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.in_game = False

        self.game_menu = GameMenu()
        self.pause_menu = PauseMenu()
        self.dialog_box = DialogBox()
        self.hud = HUD()

        self.scene_manager = SceneManager(self)
        self.save_manager = SaveManager()
        self.battle_manager = BattleManager(self)

        self.pending_scene_change = None
        self.pending_battle = None

        self.sounds = self._load_sounds()

    def _load_sounds(self):
        sounds = {}
        sound_files = {
            "swk": os.path.join(SOUND_DIR, "swk.wav"),
            "nmw": os.path.join(SOUND_DIR, "nmw.mp3"),
            "bgm": os.path.join(SOUND_DIR, "aigei.mp3"),
        }
        for name, path in sound_files.items():
            if os.path.exists(path):
                try:
                    sound = pygame.mixer.Sound(path)
                    sounds[name] = sound
                except pygame.error:
                    pass
        return sounds

    def play_sound(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.battle_manager.update_cooldown(dt)

            try:
                if not self.in_game:
                    self.run_menu(dt)
                elif self.battle_manager.battle_active:
                    self.battle_manager.run_battle(dt)
                else:
                    self.run_game(dt)
            except Exception as e:
                print(f"游戏错误: {e}")
                traceback.print_exc()
                self.running = False

            if self.pending_scene_change:
                target = self.pending_scene_change
                self.pending_scene_change = None
                self.change_scene(target)

            if self.pending_battle:
                enemy = self.pending_battle
                self.pending_battle = None
                self.start_battle(enemy)

        if self.in_game:
            self.save_manager.save_game(self.scene_manager)
        pygame.quit()
        sys.exit()

    def run_menu(self, dt):
        if self.game_menu.hint_timer > 0:
            self.game_menu.hint_timer -= dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            result = self.game_menu.handle_event(event)
            if result == 0:
                self.start_new_game()
            elif result == 1:
                self.continue_game()
            elif result == 2:
                self.running = False

        self.game_menu.draw(self.screen)
        pygame.display.flip()

    def start_new_game(self):
        self.in_game = True
        if self.scene_manager.shared_player:
            player = self.scene_manager.shared_player
            player.hp = PLAYER_HP
            player.max_hp = PLAYER_HP
            player.mp = PLAYER_MP
            player.max_mp = PLAYER_MP
            player.attack = PLAYER_ATTACK
            player.level = 1
            player.exp = 0
            player.gold = 0
            player.hp_potion = 0
            player.mp_potion = 0
        self.scene_manager.change_scene("village")

    def continue_game(self):
        data = self.save_manager.load_game(self.scene_manager)
        if data is None:
            self.game_menu.show_no_save_hint()
            return
        self.in_game = True
        self.save_manager.apply_save_data(self.scene_manager, data)

    def run_game(self, dt):
        if self.pause_menu.hint_timer > 0:
            self.pause_menu.hint_timer -= dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.save_manager.save_game(self.scene_manager)
                    self.battle_manager.battle_active = False
                    self.battle_manager.battle_enemy = None
                    self.in_game = False
                elif event.key == pygame.K_p:
                    if not self.dialog_box.is_visible:
                        self.scene_manager.change_scene(
                            "temple" if self.scene_manager.current_scene_name == "village" else "village"
                        )
            if self.dialog_box.is_visible:
                self.dialog_box.handle_input(event)
            elif self.pause_menu.is_visible:
                result = self.pause_menu.handle_event(event)
                if result == "resume":
                    self.pause_menu.hide()
                elif result == "save":
                    self.save_manager.save_game(self.scene_manager)
                elif result == "main_menu":
                    self.save_manager.save_game(self.scene_manager)
                    self.pause_menu.hide()
                    self.battle_manager.battle_active = False
                    self.battle_manager.battle_enemy = None
                    self.in_game = False
                elif result == "quit":
                    self.running = False
            else:
                self.scene_manager.handle_event(event)

        keys = pygame.key.get_pressed()
        if not self.dialog_box.is_visible and not self.pause_menu.is_visible:
            if self.scene_manager.current_scene and self.scene_manager.current_scene.player:
                self.scene_manager.current_scene.player.handle_input(keys)
        elif self.scene_manager.current_scene and self.scene_manager.current_scene.player:
            self.scene_manager.current_scene.player.velocity = pygame.math.Vector2(0, 0)
            self.scene_manager.current_scene.player.is_moving = False

        self.scene_manager.update(dt)

        self.screen.fill(BLACK)
        self.scene_manager.draw(self.screen)

        if self.scene_manager.current_scene:
            current_scene_name = self.scene_manager.current_scene_name
            if self.scene_manager.current_scene.player:
                self.hud.draw(self.screen, self.scene_manager.current_scene.player, current_scene_name)

        self.dialog_box.draw(self.screen)
        self.pause_menu.draw(self.screen)

        pygame.display.flip()

    def change_scene(self, scene_name):
        self.scene_manager.change_scene(scene_name)

    def start_battle(self, enemy):
        self.battle_manager.start_battle(enemy)
