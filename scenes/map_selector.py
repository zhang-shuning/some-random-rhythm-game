'''UI where you choose the specific map'''

from scenes.gameplay_scripts import *
from modules.scripts import handle_fblits
from modules.classes import Scene, DrawbleRect

class MapSelectorScene(Scene):
    '''Scene for map selector'''
    @override
    def scene_init(self):
        self.selector = DrawbleRect(self.game, 10, (1000, 120), (1000, 880), (255,0,0))
        self.search_bar = DrawbleRect(self.game, 10, (1000, 10), (920, 80), (0,255,0))
        self.replay_box = DrawbleRect(self.game, 10, (80, 200), (720, 650), (0,0,255))
        self.title = DrawbleRect(self.game, 10, (80, 10), (720, 90), (255,0,0))
        self.details = DrawbleRect(self.game, 10, (80, 100), (720, 90), (0,255,0))
        self.back_button = Button(self.game, "Back", priority=10, pos=(0, 900), on_press=self.back,
                                  rect_size=(300, 180), rect_color=(0,255,0))

        obj_list = (self.selector, self.search_bar, self.replay_box, self.title, self.details, self.back_button)
        for i in obj_list:
            i.draw()

    def render(self, screen):
        if self.game.ticks % FRAME_FREQUENCY == 0:
            screen.fill((152,100,0))
            screen.fblits(handle_fblits(self.drawn_list))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.back()

    def back(self):
        self.game.load_scene("level_selector")
