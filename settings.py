import os

# 游戏窗口设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "西游记"

# 路径设置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESOURCE_DIR = os.path.join(BASE_DIR, "resource")
IMG_DIR = os.path.join(RESOURCE_DIR, "img")
TMX_DIR = os.path.join(RESOURCE_DIR, "tmx")
SOUND_DIR = os.path.join(RESOURCE_DIR, "sound")
FONT_DIR = os.path.join(RESOURCE_DIR, "font")

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

# 玩家设置
PLAYER_SPEED = 6
PLAYER_SIZE = (64, 64)

# 动画帧率
ANIMATION_SPEED = 0.15

# 地图场景配置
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

# 角色精灵图配置
PLAYER_SPRITES = {
    "down": [os.path.join(IMG_DIR, "swk", f"0000{i}.tga") for i in range(4)],
    "left": [os.path.join(IMG_DIR, "swk", f"0100{i}.tga") for i in range(4)],
    "up": [os.path.join(IMG_DIR, "swk", f"0200{i}.tga") for i in range(4)],
    "right": [os.path.join(IMG_DIR, "swk", f"0300{i}.tga") for i in range(4)]
}

# NPC配置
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

# 对话框设置
DIALOG_HEIGHT = 150
DIALOG_PADDING = 20
DIALOG_BG_COLOR = (0, 0, 0, 200)
DIALOG_TEXT_COLOR = (255, 255, 255)

# 战斗设置
BATTLE_SPEED = 0.5
PLAYER_HP = 100
PLAYER_MP = 50
PLAYER_ATTACK = 20
ENEMY_HP = 80
ENEMY_ATTACK = 15