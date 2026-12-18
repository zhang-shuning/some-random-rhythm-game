'''UI where you choose the specific map'''

from random import randint
from scenes.gameplay_scripts import *
from modules.scripts import handle_fblits
from classes.ui_elements import DrawbleRect
from classes.scenes import Scene

class MapSelectorScene(Scene):
    '''Scene for map selector'''
    @override
    def scene_init(self):
        self.selector = DrawbleRect(self.game, 10, (1000, 120), (1000, 720), (255,0,0))
        self.search_bar = DrawbleRect(self.game, 10, (1000, 10), (920, 80), (0,255,0))
        self.replay_box = DrawbleRect(self.game, 10, (80, 200), (720, 650), (0,0,255))
        self.title = DrawbleRect(self.game, 10, (80, 10), (720, 90), (255,0,0))
        self.details = DrawbleRect(self.game, 10, (80, 100), (720, 90), (0,255,0))
        self.back_button = Button(self.game, "Back", priority=10, pos=(0, 900), on_press=self.back,
                                  rect_size=(300, 180), rect_color=(0,255,0))

        self.back_list = []
        self.new_rect_list = []
        self.first_pos = (-1,-1)
        self.second_pos = (0,0)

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
                for i in self.new_rect_list:
                    print(repr(i))
                self.back()
            elif event.key == pygame.K_a:
                for i in self.new_rect_list:
                    print(repr(i))
            elif event.key == pygame.K_z:
                if len(self.new_rect_list) != 0:
                    self.new_rect_list[-1].stop_draw()
                    self.back_list.append(self.new_rect_list[-1])
                    self.new_rect_list.pop()
            elif event.key == pygame.K_x:
                if len(self.back_list) != 0:
                    self.new_rect_list.append(self.back_list[-1])
                    self.new_rect_list[-1].draw()
                    self.back_list.pop()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.first_pos = pygame.mouse.get_pos()
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.first_pos == (-1, -1):
                return
            self.back_list.clear()
            self.second_pos = pygame.mouse.get_pos()
            top_left = (min(self.first_pos[0], self.second_pos[0]), min(self.first_pos[1], self.second_pos[1]))
            size = (abs(self.first_pos[0]-self.second_pos[0]), abs(self.first_pos[1]-self.second_pos[1]))
            self.new_rect_list.append(DrawbleRect(self.game,11,top_left,size,(randint(0,255), randint(0,255), randint(0,255))))
            self.new_rect_list[-1].draw()

    def back(self):
        self.game.load_scene("level_selector")
