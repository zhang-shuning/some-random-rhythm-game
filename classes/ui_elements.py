'''This file contains the classes used in the game!'''
# pylint: disable=function-redefined
from typing import override, TYPE_CHECKING
from collections.abc import Callable
from abc import ABC, abstractmethod
import logging

import pygame

from modules.constants import *

if TYPE_CHECKING:
    from main import GameController

_logger = logging.getLogger(__name__)
_logger.setLevel(logging.DEBUG)

class AbstractDrawable(ABC):
    '''Abstract class defining drawable classes'''
    @abstractmethod
    def draw(self):
        pass

    @abstractmethod
    def stop_draw(self):
        pass

class DrawnEntity(AbstractDrawable):
    '''This is the base class for all entities that get drawn on screen.'''
    def __init__(self, game:GameController, priority:int, pos:tuple[int,int]|list[int], origin = (0,0), center=False, is_global=False) -> None:
        '''If scene is none, then it it is global'''
        self.orig_pos = pos
        self.pos = pos
        self.priority = priority
        self.entities = [] # Ordered so first thing appended is first
        self.to_send = ([], 0, 0)
        self.is_drawn = False
        self.origin = origin
        if center:
            self.origin = (.5,.5)
        if is_global:
            self.drawn_list = game.global_draw_list
        else:
            self.drawn_list = game.get_scene().drawn_list
        self.setup()

    def setup(self, entity_index=0) -> None:
        '''
        Where the entities get appended to the entitylist.\n
        Meant to be overridden.
        '''
        self.change_pos(self.entities[entity_index])

    @override
    def stop_draw(self) -> None:
        '''Updates the to_send list, removes it if it doesn't already exist in draw list'''
        if self.to_send in self.drawn_list:
            self.drawn_list.remove(self.to_send)
        self.to_send = [self.entities, self.pos, self.priority]
        self.is_drawn = False

    @override
    def draw(self) -> None:
        '''Adds the entity to the draw list'''
        self.stop_draw()
        self.drawn_list.append(self.to_send)
        self.is_drawn = True

    def update_priority(self, priority):
        '''Changes priority but text needs to be redrawn'''
        self.priority = priority

    def change_pos(self, surface):
        if self.origin != (0,0):
            x = int(self.orig_pos[0] - surface.get_width() * self.origin[0])
            y = int(self.orig_pos[1] - surface.get_height() * self.origin[1])
            #print(f"origin {self.origin} old pos {self.orig_pos} new pos {(x,y)}")
            self.pos = (x,y)

class DrawbleRect(AbstractDrawable):
    '''No origin because I don't feel like it'''
    def __init__(self, game:GameController, priority, pos, size:tuple[int,int]|list[int], color, is_global = False) -> None:
        self.pos=pos
        self.priority=priority
        self.size = size
        self.color = color
        self.rect = pygame.surface.Surface(size=size)
        self.rect.fill(color=color)
        self.to_send = [[self.rect], pos, priority]
        if is_global:
            self.drawn_list = game.global_draw_list
        else:
            self.drawn_list = game.get_scene().drawn_list

    @override
    def stop_draw(self) -> None:
        '''Updates the to_send list, removes it if it doesn't already exist in draw list'''
        if self.to_send in self.drawn_list:
            self.drawn_list.remove(self.to_send)
        self.to_send = [[self.rect], self.pos, self.priority]

    @override
    def draw(self) -> None:
        '''Adds the entity to the draw list'''
        self.stop_draw()
        self.drawn_list.append(self.to_send)

    def __repr__(self) -> str:
        return f"DrawableRect(game, {self.priority}, {self.pos}, {self.size}, {self.color})"

class Text(DrawnEntity):
    '''This class is for text on screen'''
    def __init__(self, game:GameController, text:str, pos:tuple[int,int], priority:int, font_size:int = 30, origin = (0,0),
                text_color:tuple[int,int,int] = (255, 255, 255),
                bg_color:tuple[int,int,int]|None = None, is_global:bool = False) -> None:
        self.text = text
        self.font_size = font_size
        self.text_color = text_color
        self.bg_color = bg_color
        super().__init__(game, priority, pos, origin=origin, is_global=is_global)

    @override
    def setup(self, entity_index=0):
        self.current_text = self.get_text()
        self.entities.append(self.current_text)
        super().setup(entity_index=entity_index)

    def get_text(self) -> pygame.Surface:
        '''Returns the text object from the data in the class'''
        if self.bg_color:
            return pygame.font.Font(size=self.font_size).render(
                self.text, True, self.text_color, self.bg_color)
        #Transparent
        return pygame.font.Font(size=self.font_size).render(
            self.text, True, self.text_color)

    def update_text(self, text):
        '''Updates text without stopping'''
        self.text = text
        new_text = self.get_text()
        self.entities[self.entities.index(self.current_text)] = new_text
        self.current_text = new_text
        super().setup(entity_index=0)

    def update_and_stop_text(self, text):
        '''Stops text if it's running, and updates text'''
        self.update_text(text)
        self.stop_draw()

    def update_and_draw_text(self, text):
        '''Draws text while updating it'''
        self.update_text(text)
        self.draw()

class Sprite(DrawnEntity):
    '''Class with sprites'''
    def __init__(self, game, priority, pos, image_name, origin = (0,0)) -> None:
        self.image = game.images_dict.get(image_name)
        if self.image is None:
            _logger.fatal("Texture %s not found!\nExiting...", image_name)
            game.running = False
            self.image = pygame.Surface(size=(100, 100))
            self.image.fill((100, 100, 100))
        super().__init__(game, priority, pos, origin=origin)

    @override
    def setup(self, entity_index=0) -> None:
        self.entities.append(self.image)

class Button(Text):
    '''The function runs when the user clicks on the button.'''
    def __init__(self, game:GameController, text: str, pos: tuple[int, int], priority: int, font_size: int = 30, origin = (0,0),
                text_color: tuple[int, int, int] = (255, 255, 255), bg_color: tuple[int, int, int] | None = None,
                rect_color = (0,0,0), rect_size = (0, 0), rect_texture = None, on_press:Callable = lambda: None, ) -> None:
        #Rect is a seperate rect around the text
        self.rect_color = rect_color
        self.rect_size = rect_size
        self.on_press = on_press
        self.cur_rect_and_func = None
        self.rect_list = game.button_list
        super().__init__(game, text, pos, priority, font_size, origin, text_color, bg_color)
    def update_rect(self):
        if self.cur_rect_and_func in self.rect_list:
            self.rect_list.remove(self.cur_rect_and_func)
        self.cur_rect_and_func = (pygame.Rect(self.pos, self.rect_size), self.on_press)
        self.rect_list.append(self.cur_rect_and_func)
    @override
    def setup(self, entity_index=0):
        surface = pygame.Surface(size=self.rect_size)
        surface.fill(self.rect_color)
        self.entities.append(surface)
        super().setup(entity_index)
    @override
    def draw(self) -> None:
        super().draw()
        self.update_rect()
    @override
    def stop_draw(self) -> None:
        if self.cur_rect_and_func in self.rect_list:
            self.rect_list.remove(self.cur_rect_and_func)
        return super().stop_draw()
