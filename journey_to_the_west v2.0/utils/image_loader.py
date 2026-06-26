import pygame
import os


def load_image(filename, colorkey=None, alpha=True):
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


def scale_image(image, size):
    if image:
        return pygame.transform.scale(image, size)
    return None


def get_image_rect(image, x, y):
    if image:
        rect = image.get_rect()
        rect.x = x
        rect.y = y
        return rect
    return None
