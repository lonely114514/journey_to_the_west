import os

# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# RESOURCE_DIR = os.path.join(BASE_DIR, "resource")
# IMG_DIR = os.path.join(RESOURCE_DIR, "img")
# TMX_DIR = os.path.join(RESOURCE_DIR, "tmx")
# SOUND_DIR = os.path.join(RESOURCE_DIR, "sound")
# FONT_DIR = os.path.join(RESOURCE_DIR, "font")
# SAVE_FILE = os.path.join(BASE_DIR, "savegame.json")

BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESOURCE_DIR: str = os.path.join(BASE_DIR, "resource")
IMG_DIR: str = os.path.join(RESOURCE_DIR, "img")
TMX_DIR: str = os.path.join(RESOURCE_DIR, "tmx")
SOUND_DIR: str = os.path.join(RESOURCE_DIR, "sound")
FONT_DIR: str = os.path.join(RESOURCE_DIR, "font")
SAVE_FILE: str = os.path.join(BASE_DIR, "save.json")
