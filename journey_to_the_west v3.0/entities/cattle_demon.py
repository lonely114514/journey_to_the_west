import pygame
import random
from config import PLAYER_SIZE, ANIMATION_SPEED, BOSS_HP, ENEMY_HP, ENEMY_ATTACK, BOSS_ATTACK
from entities.npc_base import NPC


class CattleDemon(NPC):
    has_multiple_states = True
    can_walk = False

    _opposite = {"down": "up", "up": "down", "left": "right", "right": "left"}

    default_dialog = [
        "哈哈哈，我是牛魔王！",
        "想从这里过去，先过我这关！",
        "来吧，让我看看你的本事！",
        "就凭你也想打败我？",
        "我的牛角可不是摆设！",
        "哼哼，有点意思！",
        "这一击如何？",
        "我不会让你过去的！",
    ]

    def __init__(self, x, y, is_boss=False, name="牛魔王", dialog=None):
        self.is_enemy = True
        self.is_boss = is_boss
        self.hp = BOSS_HP if is_boss else ENEMY_HP
        self.max_hp = self.hp
        self.attack = BOSS_ATTACK if is_boss else ENEMY_ATTACK
        self.is_attacking = False
        self.attack_frame = 0
        self.is_dying = False
        self.death_frame = 0
        self.is_dead = False
        self.in_battle = False
        self.is_hurt = False
        self.hurt_frame = 0
        self.hurt_timer = 0
        self.battle_state = "idle"
        self.move_center = pygame.math.Vector2(x, y)
        self.move_radius = 100
        super().__init__(x, y, "cattle", name, dialog or self.default_dialog)

    def set_battle_direction(self, target_pos):
        dx = target_pos.x - self.position.x
        dy = target_pos.y - self.position.y
        if abs(dx) > abs(dy):
            self.direction = "right" if dx > 0 else "left"
        else:
            self.direction = "down" if dy > 0 else "up"

    def play_attack_anim(self):
        self.is_attacking = True
        self.attack_frame = 0

    def play_death_anim(self):
        self.is_dying = True
        self.death_frame = 0

    def play_hurt_anim(self):
        self.is_hurt = True
        self.hurt_frame = 0
        self.hurt_timer = 0.5

    def _update_state(self, dt):
        if self.is_dying:
            self._update_dying(dt)
        elif self.is_hurt:
            self._update_hurt(dt)
        elif self.is_attacking:
            self._update_attacking(dt)
        elif not self.in_battle:
            self._update_normal(dt)
        elif self.battle_state == "chase":
            self._update_run(dt)
        else:
            self._update_battle_idle(dt)

    def _update_dying(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            frames = self.sprites.get("die", {}).get(self.direction, [])
            if not frames:
                self.is_dead = True
                return
            if self.death_frame < len(frames) - 1:
                self.death_frame += 1
            else:
                self.is_dead = True

    def _update_attacking(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            self.attack_frame += 1
            frames = self.sprites.get("attack", {}).get(self.direction, [])
            if frames and self.attack_frame >= len(frames):
                self.is_attacking = False
                self.attack_frame = 0

    def _update_hurt(self, dt):
        self.hurt_timer -= dt
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            frames = self.get_hurt_frames()
            if frames:
                self.hurt_frame = (self.hurt_frame + 1) % len(frames)
        if self.hurt_timer <= 0:
            self.is_hurt = False
            self.hurt_frame = 0

    def _update_normal(self, dt):
        self.walk_timer += dt
        if self.walk_timer >= self.walk_duration:
            self.is_walking = not self.is_walking
            self.walk_timer = 0
            if self.is_walking:
                self.walk_duration = random.uniform(1.0, 3.0)
                self._pick_direction_in_range()
            else:
                self.idle_duration = random.uniform(1.0, 3.0)
                self.current_frame = 0

        if self.is_walking:
            self._move_within_range(dt)
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                frames = self.sprites.get("walk", {}).get(self.direction, [])
                if frames:
                    self.current_frame = (self.current_frame + 1) % len(frames)
        else:
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                dir_frames = self.sprites.get("idle", {}).get(self.direction, [])
                if dir_frames:
                    self.current_frame = (self.current_frame + 1) % len(dir_frames)

    def _update_battle_idle(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            b_frames = self.sprites.get("battle_idle", [])
            if b_frames:
                self.current_frame = (self.current_frame + 1) % len(b_frames)

    def _update_run(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_SPEED * 0.6:
            self.animation_timer = 0
            run_frames = self.sprites.get("run", {}).get(self.direction, [])
            if run_frames:
                self.current_frame = (self.current_frame + 1) % len(run_frames)

    def _pick_direction_in_range(self):
        directions = ["down", "up", "left", "right"]
        random.shuffle(directions)
        for d in directions:
            dx, dy = self._get_velocity(d)
            new_pos = self.position + pygame.math.Vector2(dx * self.walk_duration * 60, dy * self.walk_duration * 60)
            if self.move_center.distance_to(new_pos) <= self.move_radius:
                self.direction = d
                return
        self.direction = random.choice(directions)

    def _move_within_range(self, dt):
        dx, dy = self._get_velocity(self.direction)
        new_x = self.position.x + dx
        new_y = self.position.y + dy

        new_x, new_y = self._clamp_to_bounds(new_x, new_y)
        new_x, new_y = self._check_wall_collision(new_x, new_y, dx, dy)

        new_pos = pygame.math.Vector2(new_x, new_y)
        if self.move_center.distance_to(new_pos) <= self.move_radius:
            self.position.x = new_x
            self.position.y = new_y
        else:
            self.direction = self._opposite.get(self.direction, self.direction)
            self.walk_timer = 0
            self.walk_duration = random.uniform(1.0, 3.0)

        self.rect.center = self.position

    def get_hurt_frames(self):
        return self.sprites.get("station", {}).get(self.direction, [])

    def get_run_frames(self):
        return self.sprites.get("run", {}).get(self.direction, [])

    def get_animation_frames(self, direction=None):
        if direction is None:
            direction = self.direction

        if self.is_dying:
            return self.sprites.get("die", {}).get(direction, [])
        if self.is_hurt:
            return self.get_hurt_frames()
        if self.is_attacking:
            return self.sprites.get("attack", {}).get(direction, [])
        if self.battle_state == "chase":
            return self.sprites.get("run", {}).get(direction, [])
        if getattr(self, 'is_walking', False):
            return self.sprites.get("walk", {}).get(direction, [])
        if getattr(self, 'in_battle', False):
            return self.sprites.get("battle_idle", [])
        return self.sprites.get("idle", {}).get(direction, [])

    def get_current_image(self):
        frames = self.get_animation_frames()
        if frames:
            if self.is_dying:
                die_frames = self.sprites.get("die", {}).get(self.direction, [])
                if die_frames:
                    return die_frames[self.death_frame % len(die_frames)]
            if self.is_hurt:
                return frames[self.hurt_frame % len(frames)]
            if self.is_attacking:
                attack_frames = self.sprites.get("attack", {}).get(self.direction, [])
                if attack_frames:
                    return attack_frames[self.attack_frame % len(attack_frames)]
            return frames[self.current_frame % len(frames)]
        surf = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        surf.fill((0, 200, 0, 180))
        return surf