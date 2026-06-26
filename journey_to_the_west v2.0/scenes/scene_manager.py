from scenes.village_scene import VillageScene
from scenes.temple_scene import TempleScene


class SceneManager:
    def __init__(self, game):
        self.game = game
        self.scenes = {}
        self.current_scene = None
        self.current_scene_name = ""

        self.scenes["village"] = VillageScene(game)
        self.scenes["temple"] = TempleScene(game)

    def change_scene(self, scene_name):
        if scene_name in self.scenes:
            self.game.dialog_box.is_visible = False
            self.game.dialog_box.texts = []
            self.game.dialog_box.current_text_index = 0
            self.game.dialog_box.on_close = None
            self.current_scene = self.scenes[scene_name]
            self.current_scene_name = scene_name
            self.current_scene.enter()

    def handle_event(self, event):
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt):
        if self.current_scene:
            self.current_scene.update(dt)

    def draw(self, surface):
        if self.current_scene:
            self.current_scene.draw(surface)
