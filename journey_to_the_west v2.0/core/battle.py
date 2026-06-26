import pygame

from ui import BattleUI


class BattleManager:
    def __init__(self, game):
        self.game = game
        self.battle_ui = BattleUI()
        self.battle_active = False
        self.battle_enemy = None
        self.battle_turn = "player"
        self.battle_selected_index = 0
        self.battle_text = ""
        self.battle_text_timer = 0
        self.battle_cooldown = 0

    def start_battle(self, enemy):
        if self.battle_cooldown > 0:
            return
        self.battle_active = True
        self.battle_enemy = enemy
        enemy.in_battle = True
        enemy.is_walking = False
        self.battle_turn = "player"
        self.battle_selected_index = 0
        self.battle_text = f"遭遇了{enemy.name}！"
        self.battle_text_timer = 2.0
        self.game.play_sound("nmw")

    def run_battle(self, dt):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game.running = False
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

        self.battle_ui.update_effect(dt)

        if self.battle_text_timer > 0:
            self.battle_text_timer -= dt
            if self.battle_text_timer <= 0:
                self.battle_text = ""
                if self.battle_turn == "enemy":
                    self.enemy_attack()
                elif self.battle_turn == "end":
                    self.end_battle()

        if self.battle_turn == "dying" and self.battle_text_timer <= 0:
            if getattr(self.battle_enemy, 'is_dead', False):
                player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
                if player:
                    player.gain_exp(50)
                self.battle_text = f"击败了{self.battle_enemy.name}！"
                self.battle_text_timer = 2.0
                self.battle_turn = "end"

        self.game.screen.fill((0, 0, 0))

        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if player and self.battle_enemy:
            self.battle_ui.draw_battle_scene(self.game.screen, player, self.battle_enemy)

        self.battle_ui.draw_battle_menu(self.game.screen, self.battle_selected_index)

        if self.battle_text:
            self.battle_ui.draw_battle_text(self.game.screen, self.battle_text)

        pygame.display.flip()

    def execute_battle_action(self, action_index):
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if not player or not self.battle_enemy:
            return

        if action_index == 0:
            self._execute_attack(player)
        elif action_index == 1:
            self._execute_magic(player)
        elif action_index == 2:
            self._execute_item(player)
        elif action_index == 3:
            self._execute_flee()

    def _execute_attack(self, player):
        damage = player.attack + 5
        self.battle_enemy.hp = max(0, self.battle_enemy.hp - damage)
        self.battle_text = f"孙悟空攻击！造成{damage}点伤害！"
        self.battle_text_timer = 1.5
        self.game.play_sound("swk")
        self.battle_ui.play_effect("appear", "player")
        self.battle_ui.play_effect("disappear", "enemy")

        if self.battle_enemy.hp <= 0:
            if hasattr(self.battle_enemy, 'play_death_anim'):
                self.battle_enemy.play_death_anim()
            self.battle_turn = "dying"
            return

        self.battle_turn = "enemy"
        self.battle_text_timer = 1.5

    def _execute_magic(self, player):
        if player.use_mp(10):
            damage = player.attack * 2
            self.battle_enemy.hp = max(0, self.battle_enemy.hp - damage)
            self.battle_text = f"孙悟空使用法术！造成{damage}点伤害！"
            self.game.play_sound("swk")
            self.battle_ui.play_effect("appear", "player")
            self.battle_ui.play_effect("disappear", "enemy")
        else:
            self.battle_text = "法力值不足！"
            self.battle_text_timer = 1.5
            return

        if self.battle_enemy.hp <= 0:
            if hasattr(self.battle_enemy, 'play_death_anim'):
                self.battle_enemy.play_death_anim()
            self.battle_turn = "dying"
            return

        self.battle_turn = "enemy"
        self.battle_text_timer = 1.5

    def _execute_item(self, player):
        player.heal(30)
        self.battle_text = "使用了物品，恢复了30点生命值！"
        self.battle_text_timer = 1.5
        self.battle_turn = "enemy"

    def _execute_flee(self):
        self.battle_text = "逃跑成功！"
        self.battle_text_timer = 1.5
        self.battle_turn = "end"

    def enemy_attack(self):
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if not player or not self.battle_enemy:
            return

        if hasattr(self.battle_enemy, 'play_attack_anim'):
            self.battle_enemy.play_attack_anim()

        self.battle_ui.play_effect("appear", "enemy")
        self.battle_ui.play_effect("disappear", "player")

        damage = self.battle_enemy.attack
        player.take_damage(damage)
        self.battle_text = f"{self.battle_enemy.name}攻击！造成{damage}点伤害！"
        self.battle_text_timer = 1.5
        self.game.play_sound("nmw")

        if player.hp <= 0:
            self.battle_text = "你被击败了！"
            self.battle_text_timer = 2.0
            self.battle_turn = "end"
        else:
            self.battle_turn = "player"

    def end_battle(self):
        if self.battle_enemy:
            self.battle_enemy.in_battle = False
            if getattr(self.battle_enemy, 'is_dead', False):
                self.battle_enemy.kill()

        self.battle_active = False
        self.battle_enemy = None
        self.battle_text = ""
        self.battle_turn = "player"
        self.battle_cooldown = 2.0

        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if player and player.hp <= 0:
            player.hp = player.max_hp // 2
            player.position = pygame.math.Vector2(605, 1114)
            self.game.pending_scene_change = "village"

    def update_cooldown(self, dt):
        if self.battle_cooldown > 0:
            self.battle_cooldown -= dt
