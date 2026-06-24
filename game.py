import pygame
import sys
import os
from settings import *
from utils import load_image, load_sound, load_font
from ui import DialogBox, BattleUI, GameMenu, PauseMenu, HUD
from scenes import SceneManager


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
        self.battle_ui = BattleUI()
        self.hud = HUD()

        self.scene_manager = SceneManager(self)

        self.battle_active = False
        self.battle_enemy = None
        self.battle_turn = "player"
        self.battle_selected_index = 0
        self.battle_text = ""
        self.battle_text_timer = 0
        self.battle_cooldown = 0
        self.pending_scene_change = None

        self.sounds = self.load_sounds()

    def load_sounds(self):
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
            if self.battle_cooldown > 0:
                self.battle_cooldown -= dt

            try:
                if not self.in_game:
                    self.run_menu(dt)
                elif self.battle_active:
                    self.run_battle(dt)
                else:
                    self.run_game(dt)
            except Exception as e:
                print(f"游戏错误: {e}")
                import traceback
                traceback.print_exc()
                self.running = False

            if self.pending_scene_change:
                target = self.pending_scene_change
                self.pending_scene_change = None
                self.change_scene(target)

        pygame.quit()
        sys.exit()

    def run_menu(self, dt):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            result = self.game_menu.handle_event(event)
            if result == 0:
                self.start_new_game()
            elif result == 2:
                self.running = False

        self.game_menu.draw(self.screen)
        pygame.display.flip()

    def start_new_game(self):
        self.in_game = True
        self.scene_manager.change_scene("village")

    def run_game(self, dt):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.pause_menu.show()
                elif event.key == pygame.K_p:
                    if not self.dialog_box.is_visible and not self.pause_menu.is_visible:
                        self.scene_manager.change_scene(
                            "temple" if self.scene_manager.current_scene_name == "village" else "village"
                        )

            if self.dialog_box.is_visible:
                self.dialog_box.handle_input(event)
            elif self.pause_menu.is_visible:
                pass
            else:
                self.scene_manager.handle_event(event)

        keys = pygame.key.get_pressed()
        if not self.dialog_box.is_visible and not self.pause_menu.is_visible:
            if self.scene_manager.current_scene and self.scene_manager.current_scene.player:
                self.scene_manager.current_scene.player.handle_input(keys)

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
        if self.battle_cooldown > 0:
            return
        self.battle_active = True
        self.battle_enemy = enemy
        self.battle_turn = "player"
        self.battle_selected_index = 0
        self.battle_text = f"遭遇了{enemy.name}！"
        self.battle_text_timer = 2.0
        self.play_sound("nmw")

    def run_battle(self, dt):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            elif event.type == pygame.KEYDOWN:
                if self.battle_text_timer > 0:
                    continue

                if self.battle_turn == "player":
                    if event.key == pygame.K_UP:
                        self.battle_selected_index = (self.battle_selected_index - 1) % 4
                    elif event.key == pygame.K_DOWN:
                        self.battle_selected_index = (self.battle_selected_index + 1) % 4
                    elif event.key == pygame.K_LEFT:
                        self.battle_selected_index = (self.battle_selected_index - 2) % 4
                    elif event.key == pygame.K_RIGHT:
                        self.battle_selected_index = (self.battle_selected_index + 2) % 4
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.execute_battle_action(self.battle_selected_index)

        if self.battle_enemy:
            self.battle_enemy.update(dt)

        if self.battle_text_timer > 0:
            self.battle_text_timer -= dt
            if self.battle_text_timer <= 0:
                self.battle_text = ""
                if self.battle_turn == "enemy":
                    self.enemy_attack()
                elif self.battle_turn == "end":
                    self.end_battle()

        self.screen.fill(BLACK)

        player = self.scene_manager.current_scene.player if self.scene_manager.current_scene else None
        if player and self.battle_enemy:
            self.battle_ui.draw_battle_scene(self.screen, player, self.battle_enemy)

        self.battle_ui.draw_battle_menu(self.screen, self.battle_selected_index)

        if self.battle_text:
            self.battle_ui.draw_battle_text(self.screen, self.battle_text)

        pygame.display.flip()

    def execute_battle_action(self, action_index):
        player = self.scene_manager.current_scene.player if self.scene_manager.current_scene else None
        if not player or not self.battle_enemy:
            return

        if action_index == 0:
            damage = player.attack + 5
            self.battle_enemy.hp -= damage
            self.battle_text = f"孙悟空攻击！造成{damage}点伤害！"
            self.battle_text_timer = 1.5
            self.play_sound("swk")

            if self.battle_enemy.hp <= 0:
                self.battle_text = f"击败了{self.battle_enemy.name}！"
                self.battle_text_timer = 2.0
                self.battle_turn = "end"
                player.gain_exp(50)
                return

            self.battle_turn = "enemy"
            self.battle_text_timer = 1.5

        elif action_index == 1:
            if player.use_mp(10):
                damage = player.attack * 2
                self.battle_enemy.hp -= damage
                self.battle_text = f"孙悟空使用法术！造成{damage}点伤害！"
                self.play_sound("swk")
            else:
                self.battle_text = "法力值不足！"
                self.battle_text_timer = 1.5
                return

            if self.battle_enemy.hp <= 0:
                self.battle_text = f"击败了{self.battle_enemy.name}！"
                self.battle_text_timer = 2.0
                self.battle_turn = "end"
                player.gain_exp(50)
                return

            self.battle_turn = "enemy"
            self.battle_text_timer = 1.5

        elif action_index == 2:
            player.heal(30)
            self.battle_text = "使用了物品，恢复了30点生命值！"
            self.battle_text_timer = 1.5
            self.battle_turn = "enemy"

        elif action_index == 3:
            self.battle_text = "逃跑成功！"
            self.battle_text_timer = 1.5
            self.battle_turn = "end"

    def enemy_attack(self):
        player = self.scene_manager.current_scene.player if self.scene_manager.current_scene else None
        if not player or not self.battle_enemy:
            return

        if hasattr(self.battle_enemy, 'play_attack_anim'):
            self.battle_enemy.play_attack_anim()

        damage = self.battle_enemy.attack
        player.take_damage(damage)
        self.battle_text = f"{self.battle_enemy.name}攻击！造成{damage}点伤害！"
        self.battle_text_timer = 1.5
        self.play_sound("nmw")

        if player.hp <= 0:
            self.battle_text = "你被击败了！"
            self.battle_text_timer = 2.0
            self.battle_turn = "end"
        else:
            self.battle_turn = "player"

    def end_battle(self):
        self.battle_active = False
        self.battle_enemy = None
        self.battle_text = ""
        self.battle_turn = "player"
        self.battle_cooldown = 2.0

        player = self.scene_manager.current_scene.player if self.scene_manager.current_scene else None
        if player and player.hp <= 0:
            player.hp = PLAYER_HP // 2
            player.position = pygame.math.Vector2(605, 1114)
            self.pending_scene_change = "village"