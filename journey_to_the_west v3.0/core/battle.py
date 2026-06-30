import pygame
import math
from ui import BattleUI
from config import BOSS_ATTACK


class BattleManager:
    def __init__(self, game):
        self.game = game
        self.battle_ui = BattleUI()
        self.battle_active = False
        self.battle_enemy = None
        self.battle_cooldown = 0
        
        self.player_pos = pygame.math.Vector2(0, 0)
        self.enemy_pos = pygame.math.Vector2(0, 0)
        self.player_vel = pygame.math.Vector2(0, 0)
        self.enemy_vel = pygame.math.Vector2(0, 0)
        
        self.player_attack_cooldown = 0
        self.enemy_attack_cooldown = 0
        self.player_attack_range = 80
        self.enemy_attack_range = 60
        self.player_attack_damage = 20
        self.enemy_attack_damage = 15
        
        self.skill_cooldown = 0
        self.skill_cooldown_max = 3.0
        self.skill_damage = 50
        self.skill_active = False
        self.skill_timer = 0
        
        self.battle_text = ""
        self.battle_text_timer = 0
        
        self.battle_area = pygame.Rect(0, 0, 800, 600)
        
        self.enemy_ai_timer = 0
        self.enemy_ai_interval = 1.0
        self.enemy_state = "idle"
        
        self.battle_result = None
        self.death_screen_active = False
        self.death_screen_timer = 0
        self.death_screen_duration = 3.0
        
    def start_battle(self, enemy):
        if self.battle_cooldown > 0:
            return
            
        self.battle_active = True
        self.battle_enemy = enemy
        enemy.in_battle = True
        enemy.is_walking = False
        
        self.player_pos = pygame.math.Vector2(200, 300)
        self.enemy_pos = pygame.math.Vector2(600, 300)
        self.player_vel = pygame.math.Vector2(0, 0)
        self.enemy_vel = pygame.math.Vector2(0, 0)
        
        self.player_attack_cooldown = 0
        self.enemy_attack_cooldown = 0
        self.skill_cooldown = 0
        self.skill_active = False
        
        self.enemy_ai_timer = 0
        self.enemy_state = "chase"
        
        self.battle_result = None
        
        self.battle_text = f"遭遇了{enemy.name}！"
        self.battle_text_timer = 2.0
        self.game.play_sound("nmw")
        
    def run_battle(self, dt):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game.running = False
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.end_battle("flee")
                    return
                elif event.key == pygame.K_j:
                    self.player_attack()
                elif event.key == pygame.K_k:
                    self.player_skill()
                elif event.key == pygame.K_r:
                    self.use_hp_potion()
                elif event.key == pygame.K_q:
                    self.use_mp_potion()
        
        self.update_player_movement(dt)
        self.update_enemy_ai(dt)
        self.update_cooldowns(dt)
        self.check_collisions()
        
        if self.battle_text_timer > 0:
            self.battle_text_timer -= dt
            if self.battle_text_timer <= 0:
                self.battle_text = ""
        
        self.check_battle_result()
        self.draw_battle_scene()
        
    def update_player_movement(self, dt):
        keys = pygame.key.get_pressed()
        self.player_vel = pygame.math.Vector2(0, 0)
        
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_vel.x = -150
            if player:
                player.direction = "left"
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_vel.x = 150
            if player:
                player.direction = "right"
            
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.player_vel.y = -150
            if player:
                player.direction = "up"
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.player_vel.y = 150
            if player:
                player.direction = "down"
            
        if self.player_vel.x != 0 and self.player_vel.y != 0:
            self.player_vel *= 0.7071
            
        self.player_pos += self.player_vel * dt
        self.clamp_position(self.player_pos)
        
        if player:
            player.is_moving = self.player_vel.length() > 0
            player.update(dt)
        
    def update_enemy_ai(self, dt):
        if not self.battle_enemy:
            return
            
        if self.battle_result is not None:
            self.battle_enemy.update(dt)
            return
            
        if getattr(self.battle_enemy, 'is_dying', False) or getattr(self.battle_enemy, 'is_dead', False):
            self.battle_enemy.update(dt)
            return
            
        self.battle_enemy.position = self.enemy_pos.copy()
            
        direction_to_player = self.player_pos - self.enemy_pos
        distance = direction_to_player.length()
        
        self.battle_enemy.set_battle_direction(self.player_pos)
        
        if distance <= self.enemy_attack_range:
            self.enemy_state = "attack"
        elif distance <= 300:
            self.enemy_state = "chase"
        else:
            self.enemy_state = "idle"
            
        self.battle_enemy.battle_state = self.enemy_state
            
        if self.enemy_state == "chase":
            if direction_to_player.length() > 0:
                dir_normalized = direction_to_player.normalize()
            else:
                dir_normalized = pygame.math.Vector2(0, 0)
            self.enemy_vel = dir_normalized * 120
        elif self.enemy_state == "attack":
            self.enemy_vel = pygame.math.Vector2(0, 0)
            if not self.battle_enemy.is_attacking and self.enemy_attack_cooldown <= 0:
                self.enemy_attack()
        elif self.enemy_state == "idle":
            self.enemy_vel = pygame.math.Vector2(0, 0)
            
        self.battle_enemy.update(dt)
            
        self.enemy_pos += self.enemy_vel * dt
        self.clamp_position(self.enemy_pos)
        self.battle_enemy.position = self.enemy_pos.copy()
        self.battle_enemy.rect.center = self.enemy_pos
        
    def update_cooldowns(self, dt):
        if self.player_attack_cooldown > 0:
            self.player_attack_cooldown -= dt
            
        if self.enemy_attack_cooldown > 0:
            self.enemy_attack_cooldown -= dt
            
        if self.skill_cooldown > 0:
            self.skill_cooldown -= dt
            
        if self.skill_active:
            self.skill_timer -= dt
            if self.skill_timer <= 0:
                self.skill_active = False
                
    def clamp_position(self, pos):
        margin = 32
        pos.x = max(self.battle_area.left + margin, min(pos.x, self.battle_area.right - margin))
        pos.y = max(self.battle_area.top + margin, min(pos.y, self.battle_area.bottom - margin))
        
    def check_collisions(self):
        if not self.battle_enemy:
            return
            
        distance = self.player_pos.distance_to(self.enemy_pos)
        if distance <= self.player_attack_range and self.player_attack_cooldown <= 0:
            pass
                
        if distance <= self.enemy_attack_range and self.enemy_attack_cooldown <= 0:
            pass
                
    def player_attack(self):
        if self.player_attack_cooldown > 0 or not self.battle_enemy:
            return
            
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        damage = self.player_attack_damage + (player.attack if player else 0)
        
        distance = self.player_pos.distance_to(self.enemy_pos)
        if distance <= self.player_attack_range * 1.2:
            self.battle_enemy.hp = max(0, self.battle_enemy.hp - damage)
            self.battle_text = f"孙悟空攻击！造成{damage}点伤害！"
            self.battle_text_timer = 1.0
            
            self.game.play_sound("swk")
            self.battle_ui.play_effect("appear", "player")
            self.battle_ui.play_effect("disappear", "enemy")
            
            if hasattr(self.battle_enemy, 'play_hurt_anim'):
                self.battle_enemy.play_hurt_anim()
            
            self.player_attack_cooldown = 0.5
            
            if self.battle_enemy.hp <= 0:
                if hasattr(self.battle_enemy, 'play_death_anim') and not getattr(self.battle_enemy, 'is_dying', False):
                    self.battle_enemy.play_death_anim()
                self.battle_result = "win"
                
    def player_skill(self):
        if self.skill_cooldown > 0 or not self.battle_enemy:
            return
            
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if not player or not player.use_mp(15):
            self.battle_text = "法力值不足！"
            self.battle_text_timer = 1.0
            return
            
        damage = self.skill_damage + player.attack
        
        distance = self.player_pos.distance_to(self.enemy_pos)
        if distance <= self.player_attack_range * 2:
            self.battle_enemy.hp = max(0, self.battle_enemy.hp - damage)
            self.battle_text = f"孙悟空使用法术！造成{damage}点伤害！"
            self.battle_text_timer = 1.5
            
            self.game.play_sound("swk")
            self.battle_ui.play_effect("appear", "player")
            self.battle_ui.play_effect("disappear", "enemy")
            
            if hasattr(self.battle_enemy, 'play_hurt_anim'):
                self.battle_enemy.play_hurt_anim()
            
            self.skill_cooldown = self.skill_cooldown_max
            self.skill_active = True
            self.skill_timer = 0.5
            
            if self.battle_enemy.hp <= 0:
                if hasattr(self.battle_enemy, 'play_death_anim') and not getattr(self.battle_enemy, 'is_dying', False):
                    self.battle_enemy.play_death_anim()
                self.battle_result = "win"
                
    def use_hp_potion(self):
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if player and player.use_hp_potion():
            self.battle_text = "使用了回血丹，恢复50点生命值！"
            self.battle_text_timer = 1.0
        elif player:
            self.battle_text = "没有回血丹了！"
            self.battle_text_timer = 1.0

    def use_mp_potion(self):
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if player and player.use_mp_potion():
            self.battle_text = "使用了回蓝丹，恢复50点法力值！"
            self.battle_text_timer = 1.0
        elif player:
            self.battle_text = "没有回蓝丹了！"
            self.battle_text_timer = 1.0
            
    def enemy_attack(self):
        if self.enemy_attack_cooldown > 0 or not self.battle_enemy:
            return
        if self.battle_result is not None:
            return
            
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if not player:
            return
            
        damage = BOSS_ATTACK if getattr(self.battle_enemy, 'is_boss', False) else self.enemy_attack_damage
        
        distance = self.enemy_pos.distance_to(self.player_pos)
        if distance <= self.enemy_attack_range * 1.2:
            if hasattr(self.battle_enemy, 'play_attack_anim'):
                self.battle_enemy.play_attack_anim()
            
            player.take_damage(damage)
            self.battle_text = f"{self.battle_enemy.name}攻击！造成{damage}点伤害！"
            self.battle_text_timer = 1.0
            
            self.game.play_sound("nmw")
            self.battle_ui.play_effect("appear", "enemy")
            self.battle_ui.play_effect("disappear", "player")
            
            self.enemy_attack_cooldown = 1.0
            
            if player.hp <= 0:
                self.battle_text = "你被击败了！"
                self.battle_text_timer = 2.0
                self.battle_result = "lose"
                self.death_screen_active = True
                self.death_screen_timer = 0
                
    def check_battle_result(self):
        if self.battle_result == "win":
            if not self.battle_enemy:
                self.end_battle("win")
                return
            if not getattr(self.battle_enemy, 'is_dead', False):
                return
            player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
            if player:
                exp_reward = 450 if getattr(self.battle_enemy, 'is_boss', False) else 50
                gold_reward = 10 if getattr(self.battle_enemy, 'is_boss', False) else 1
                player.gain_exp(exp_reward)
                player.add_gold(gold_reward)
                self.battle_text = f"击败了{self.battle_enemy.name}！获得{exp_reward}经验和{gold_reward}金币！"
            else:
                self.battle_text = f"击败了{self.battle_enemy.name}！"
            self.battle_text_timer = 2.0
            self.end_battle("win")
        elif self.battle_result == "lose":
            if self.death_screen_active:
                self.death_screen_timer += 0.016
                if self.death_screen_timer >= self.death_screen_duration:
                    self.death_screen_active = False
                    self.end_battle("lose")
        elif self.battle_result == "flee":
            self.end_battle("flee")
            
    def end_battle(self, result="flee"):
        if self.battle_enemy:
            self.battle_enemy.in_battle = False
            if result == "win" and getattr(self.battle_enemy, 'is_dead', False):
                self.battle_enemy.kill()
                
        self.battle_active = False
        self.battle_enemy = None
        self.battle_text = ""
        self.battle_cooldown = 2.0
        self.battle_result = None
        self.death_screen_active = False
        self.death_screen_timer = 0
        
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if player and player.hp <= 0:
            player.hp = player.max_hp // 2
            player.position = pygame.math.Vector2(605, 1114)
            self.game.pending_scene_change = "village"
            
    def draw_battle_scene(self):
        self.game.screen.fill((0, 0, 0))
        
        player = self.game.scene_manager.current_scene.player if self.game.scene_manager.current_scene else None
        if player and self.battle_enemy and not self.death_screen_active:
            self.battle_ui.draw_realtime_battle(
                self.game.screen, 
                player, 
                self.battle_enemy,
                self.player_pos,
                self.enemy_pos,
                self.player_attack_cooldown,
                self.skill_cooldown,
                self.skill_cooldown_max
            )
            
        if self.death_screen_active:
            self.battle_ui.draw_death_screen(self.game.screen, self.death_screen_timer, self.death_screen_duration)
        elif self.battle_text:
            self.battle_ui.draw_battle_text(self.game.screen, self.battle_text)
            
        pygame.display.flip()
        
    def update_cooldown(self, dt):
        if self.battle_cooldown > 0:
            self.battle_cooldown -= dt