from config import PLAYER_SIZE
from entities.npc_base import NPC


class God(NPC):
    use_boundary_bounce = True

    default_dialog = [
        "吾乃天界神仙，特来助你一臂之力。",
        "前方有妖怪出没，需要小心。",
        "祝你一路顺风！",
        "你的修行之路还很漫长。",
        "我看你骨骼清奇，是块好料。",
        "天机不可泄露...",
        "那妖怪法力高强，务必当心。",
        "若有困难，可来此地寻我。",
    ]

    _opposite = {"down": "up", "up": "down", "left": "right", "right": "left"}

    def __init__(self, x, y, name="神仙", dialog=None):
        super().__init__(x, y, "god", name, dialog or self.default_dialog)

    def _handle_boundary(self, new_x, new_y, dx, dy):
        if self.map_bounds is None:
            return new_x, new_y
        half_w = PLAYER_SIZE[0] // 2
        half_h = PLAYER_SIZE[1] // 2
        hit = False
        if new_x < self.map_bounds.left + half_w or new_x > self.map_bounds.right - half_w:
            hit = True
            new_x = self.position.x
        if new_y < self.map_bounds.top + half_h or new_y > self.map_bounds.bottom - half_h:
            hit = True
            new_y = self.position.y
        if hit:
            self.direction = self._opposite.get(self.direction, self.direction)
        return new_x, new_y
