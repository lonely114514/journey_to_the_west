import pygame
import os


def load_image(filename, colorkey=None, alpha=True):
    """加载图片"""
    try:
        image = pygame.image.load(filename)
        if alpha:
            image = image.convert_alpha()
        else:
            image = image.convert()
        if colorkey is not None:
            if colorkey == -1:
                colorkey = image.get_at((0, 0))
            image.set_colorkey(colorkey)
        return image
    except pygame.error as e:
        print(f"无法加载图片: {filename}")
        print(e)
        return None


def load_images_from_dir(directory, pattern=None):
    """从目录加载所有图片"""
    images = []
    if not os.path.exists(directory):
        return images
    
    files = sorted(os.listdir(directory))
    for filename in files:
        if pattern and pattern not in filename:
            continue
        if filename.endswith(('.png', '.jpg', '.tga', '.bmp')):
            filepath = os.path.join(directory, filename)
            image = load_image(filepath)
            if image:
                images.append(image)
    return images


def load_sprite_sheet(directory, frames_per_direction=4):
    """加载精灵表"""
    directions = {
        "down": [],
        "left": [],
        "up": [],
        "right": []
    }
    
    if not os.path.exists(directory):
        return directions
    
    files = sorted(os.listdir(directory))
    for filename in files:
        if filename.endswith(('.png', '.jpg', '.tga', '.bmp')):
            filepath = os.path.join(directory, filename)
            image = load_image(filepath)
            if image:
                # 根据文件名前两位判断方向
                prefix = filename[:2]
                if prefix == "00":
                    directions["down"].append(image)
                elif prefix == "01":
                    directions["left"].append(image)
                elif prefix == "02":
                    directions["up"].append(image)
                elif prefix == "03":
                    directions["right"].append(image)
    
    return directions


def load_sound(filename):
    """加载音效"""
    try:
        sound = pygame.mixer.Sound(filename)
        return sound
    except pygame.error as e:
        print(f"无法加载音效: {filename}")
        print(e)
        return None


def load_font(filename, size):
    """加载字体"""
    try:
        font = pygame.font.Font(filename, size)
        return font
    except pygame.error as e:
        print(f"无法加载字体: {filename}")
        print(e)
        return pygame.font.Font(None, size)


def draw_text(surface, text, x, y, font, color=(255, 255, 255)):
    """绘制文字"""
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, (x, y))


def draw_text_with_shadow(surface, text, x, y, font, color=(255, 255, 255), shadow_color=(0, 0, 0)):
    """绘制带阴影的文字"""
    # 绘制阴影
    shadow_surface = font.render(text, True, shadow_color)
    surface.blit(shadow_surface, (x + 2, y + 2))
    # 绘制文字
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, (x, y))


def create_solid_color_image(width, height, color):
    """创建纯色图片"""
    image = pygame.Surface((width, height))
    image.fill(color)
    return image


def create_transparent_image(width, height):
    """创建透明图片"""
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    return image


def scale_image(image, size):
    """缩放图片"""
    if image:
        return pygame.transform.scale(image, size)
    return None


def get_image_rect(image, x, y):
    """获取图片的矩形区域"""
    if image:
        rect = image.get_rect()
        rect.x = x
        rect.y = y
        return rect
    return None