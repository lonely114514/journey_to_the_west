import os
from config.paths import IMG_DIR, TMX_DIR

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "西游记"

PLAYER_SPEED = 6
PLAYER_SIZE = (64, 64)

ANIMATION_SPEED = 0.15

SCENES = {
    "village": {
        "tmx": os.path.join(TMX_DIR, "village1.tmx"),
        "background": os.path.join(IMG_DIR, "village.jpg"),
        "next": "temple"
    },
    "temple": {
        "tmx": os.path.join(TMX_DIR, "temple1.tmx"),
        "background": os.path.join(IMG_DIR, "temple.jpg"),
        "next": "village"
    }
}

PLAYER_SPRITES = {
    "down": [os.path.join(IMG_DIR, "swk", f"0000{i}.tga") for i in range(4)],
    "left": [os.path.join(IMG_DIR, "swk", f"0100{i}.tga") for i in range(4)],
    "up": [os.path.join(IMG_DIR, "swk", f"0200{i}.tga") for i in range(4)],
    "right": [os.path.join(IMG_DIR, "swk", f"0300{i}.tga") for i in range(4)]
}

NPC_CONFIGS = {
    "elder": {
        "sprite_dir": os.path.join(IMG_DIR, "elder"),
        "frames_per_direction": 8
    },
    "god": {
        "sprite_dir": os.path.join(IMG_DIR, "god"),
        "frames_per_direction": 10
    },
    "cattle": {
        "sprite_dir": os.path.join(IMG_DIR, "cattle"),
        "frames_per_direction": 8
    }
}

DIALOG_HEIGHT = 150
DIALOG_PADDING = 20
DIALOG_BG_COLOR = (0, 0, 0, 200)
DIALOG_TEXT_COLOR = (255, 255, 255)

PLAYER_HP = 100
PLAYER_MP = 50
PLAYER_ATTACK = 0
ENEMY_HP = 80
BOSS_HP = 1000
ENEMY_ATTACK = 15
BOSS_ATTACK = 50
VILLAGE_PLAYER_SPEED = 3
