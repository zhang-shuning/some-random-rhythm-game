'''Temporary text console'''
from typing import TYPE_CHECKING
import pygame

from modules.classes import Scene, Text, Sprite, Button
from modules.scripts import handle_fblits
from modules.constants import *

if TYPE_CHECKING:
    from main import GameController

class LevelSelectScene(Scene):
    def __init__(self, game: GameController) -> None:
        super().__init__(game)

    def scene_init(self):
        self.background = Sprite(self.game, -1, (0,0), "title_image")
        self.play_button = Button(self.game, "Play", (1100,300), 10, rect_size=(500,100),
                                   rect_color=(100,100,0), on_press=self.goto_game)
        self.map_maker_button = Button(self.game, "Create Map", (1100,550), 10, rect_size=(500,100), on_press=self.goto_mapmaker)
        self.back_button = Button(self.game, "Back", (1100,800), 10, rect_size=(500,100),
                                   on_press=self.back, rect_color=(0,100,100))

        self.elements = (self.play_button, self.map_maker_button, self.back_button, self.background)
        for element in self.elements: 
            element.draw()

    def handle_event(self, event:pygame.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.running = False

    def render(self, screen):
        if self.game.ticks % FRAME_FREQUENCY == 0:
            screen.fill((152,100,0))
            screen.fblits(handle_fblits(self.drawn_list))
    
    def back(self):
        self.game.load_scene("main_menu")

    def goto_mapmaker(self):
        self.game.load_scene("map_maker")

    def goto_game(self):
        self.game.load_scene("gameplay")
