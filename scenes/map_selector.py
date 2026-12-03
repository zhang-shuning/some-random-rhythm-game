'''UI where you choose the specific map'''

from scenes.gameplay_scripts import *
from modules.scripts import handle_fblits
from modules.classes import Scene, DrawbleRect

class MapSelectorScene(Scene):
    '''Scene for map selector'''
    @override
    def scene_init(self):
        DrawbleRect(self.game, 10, (1000, 120), (1000, 880), (255,0,0)).draw()
        DrawbleRect(self.game, 10, (1000, 10), (920, 80), (0,255,0)).draw()
        DrawbleRect(self.game, 10, (80, 200), (720, 800), (0,0,255)).draw()
        DrawbleRect(self.game, 10, (80, 10), (720, 90), (255,0,0)).draw()
        DrawbleRect(self.game, 10, (80, 100), (720, 90), (0,255,0)).draw()

    def render(self, screen):
        if self.game.ticks % FRAME_FREQUENCY == 0:
            screen.fill((152,100,0))
            screen.fblits(handle_fblits(self.drawn_list))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.load_scene("level_selector")
