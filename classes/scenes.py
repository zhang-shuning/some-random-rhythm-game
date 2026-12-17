from typing import TYPE_CHECKING
from collections.abc import Callable
from classes.waits import Wait

if TYPE_CHECKING:
    from main import GameController
    from pygame import Rect

class Scene():
    '''
    The base class for all scenes\n
    In chronological order the methods are run in:\n
    handle_event(event) is the event handler\n
    handle_held_keys(keys) is the held key handler\n
    pre_render()/render()/after_render() is meant for rendering
    tick() increases the tick count
    '''
    def __init__(self, game:GameController) -> None:
        '''Do not put things in the __init__ because the the object will not be fully loaded, and some lists will break'''
        self.game = game
        self.args = game._scene_args
        self.scene_ticks = 0

        #Setup/internal buffers
        self.surface_dict = {} #The surface dict will store drawn lists
        self.drawn_list = [] # [[surface, pos, priority]]
        self.fblits_list = [] # list for fblits
        self.destroy_list = [] # List of object to be destroyed at end of frame
        self.rect_list:list[tuple[Rect, Callable[[]]]] = [] #List of buttons
        self.delta_time_list:list[Wait] = [] #List of delta time objects

    def __str__(self) -> str:
        return f"{self.__class__.__name__}"

    def scene_init(self):
        '''Function that runs at the start of the scene, use in place of __init__'''

    def handle_event(self, event):
        '''Handles pygame events'''

    def handle_held_keys(self, keys):
        '''Handles currently held keys'''

    def pre_render(self):
        '''Runs before rendering'''

    def render(self, screen):
        '''Render function'''

    def after_render(self):
        '''Runs after rendering'''

    def tick(self):
        '''Increments the ticks'''
        self.scene_ticks += 1

class PausableScene(Scene):
    '''Class for scenes that are pausable (likely just replay and gameplay for now)'''
    def __init__(self, game:GameController) -> None:
        self.unpaused_ticks = 0
        self.is_paused = False
        super().__init__(game)
    def tick(self):
        if not self.is_paused:
            self.unpaused_ticks += 1
        return super().tick()
