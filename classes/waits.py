'''Wait functions'''
from typing import TYPE_CHECKING, override
from collections.abc import Callable

from modules.constants import *

if TYPE_CHECKING:
    from main import GameController

class Wait():
    '''Class that is used to run code in delta ticks'''
    def __init__(self, game:GameController, delta, func:Callable, *args,
                repeats=False, is_global = False, use_unpaused_ticks = False) -> None:
        '''
        If scene is None, then it uses the global delta time list
        Otherwise, use the scene ticks
        '''

        if not is_global:
            scene = game.get_scene()
            if use_unpaused_ticks:
                self.tick = lambda:scene.unpaused_ticks #type: ignore
            else:
                self.tick = lambda:scene.scene_ticks
            self.delta_time_list = scene.delta_time_list
            scene.delta_time_list.append(self)
        else:
            self.tick = lambda:game.ticks
            self.delta_time_list = game.global_delta_time_list
            game.global_delta_time_list.append(self)
        self.repeats = repeats
        self.needed_time = self.tick() + delta*TPS_CAP
        self.func = func
        self.args = args
        if repeats:
            self.delta = delta

    def time_passed(self):
        '''Returns whether the time passed yet or not'''
        if self.tick() < self.needed_time:
            return False
        else:
            return True

    def run(self):
        '''Runs the function, repeats if its on repeat'''
        self.func(*self.args)
        if self.repeats:
            self.needed_time+=self.delta*TPS_CAP
        else:
            self.delta_time_list.remove(self)
            del self

class WaitExtendable(Wait):
    '''Wait class but the time when the function happens can be extended'''
    def __init__(self, game:GameController, delta, func:Callable, *args,
                is_global = False, use_unpaused_ticks = False) -> None:
        self.activated = False
        super().__init__( game, delta, func, *args,
                repeats=True, is_global = is_global, use_unpaused_ticks = use_unpaused_ticks)

    def set_time(self, time:int|float=-1):
        '''
        Sets timer to time seconds\n
        If it is negative, then use the default
        '''
        self.activated = True
        if time < 0:
            self.needed_time = self.delta*TPS_CAP + self.tick()
        else:
            self.needed_time = time*TPS_CAP + self.tick()

    @override
    def time_passed(self):
        if self.activated:
            return super().time_passed()
        return False

    @override
    def run(self):
        self.activated = False
        self.func()
