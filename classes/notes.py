'''Classes of notes used in gameplay'''

from abc import ABC, abstractmethod
from typing import override, TYPE_CHECKING

from classes.ui_elements import Sprite, DrawbleRect
from modules.constants import *

if TYPE_CHECKING:
    from gameplay_manager import GameplayScriptManager

class AbstractNote(ABC):
    @abstractmethod
    def judge(self) -> int:
        pass

    @abstractmethod
    def move(self):
        pass

    @abstractmethod
    def q_destroy(self):
        pass

    @abstractmethod
    def destroy(self):
        pass

class Note(Sprite, AbstractNote):
    '''Class for not long notes'''
    def __init__(self, script_manager:GameplayScriptManager, key:int) -> None:
        '''Pos is the key needed'''
        self.script_manager = script_manager
        self.game = script_manager.game
        self.jth = script_manager.jth
        self.scene = script_manager.game.get_scene()

        self.pos = [360+200*key,0]
        self.key = key
        super().__init__(self.game, -8, self.pos, "note", origin=(0,0))
        self.draw()
        script_manager.note_list[key-1].append(self)
        self.tick_needed = TIME_NEEDED + self.scene.unpaused_ticks

    def move(self) -> None:
        '''Function that moves the note'''
        self.pos[1] += SCROLL_SPEED
        #Missed note
        if self.pos[1] > VERTICAL_SIZE:
            self.jth.add_to_q(0)
            self.script_manager.miss.play()
            self.q_destroy()

    def judge(self) -> int:
        '''
        Note judgment\n
        Returns judgement score, if the judgement is not in range, return -1\n
        If it is in range, destroy the note
        '''
        #Excellent
        if self._within_range(EXCELLENT_RANGE):
            self.destroy()
            self.script_manager.hits_300 += 1
            return 300
        if self._within_range(GOOD_RANGE):
            self.destroy()
            self.script_manager.hits_200 += 1
            return 200
        if self._within_range(OK_RANGE):
            self.destroy()
            self.script_manager.hits_100 += 1
            return 100
        if self._within_range(BAD_RANGE):
            self.destroy()
            self.script_manager.hits_50 += 1
            return 50
        if self._within_range(MISS_RANGE):
            self.script_manager.miss_0 += 1
            return 0
        return -1

    def _within_range(self, range:int) -> bool:
        if self.tick_needed-range <= self.scene.unpaused_ticks <= self.tick_needed+range:
            return True
        return False

    def q_destroy(self):
        '''Queues the the note to be destroyed at the end of the frame'''
        self.scene.destroy_list.append(self)
        self.script_manager.note_hit_or_missed = True
        self.script_manager.combo = 0
        self.script_manager.miss_0 += 1

    def destroy(self):
        '''Removes itself from note and draw list'''
        self.script_manager.note_list[self.key-1].remove(self)
        self.scene.drawn_list.remove(self.to_send)

class LongNote(AbstractNote):
    '''Will maybe implement a minimum length for LNs'''
    def __init__(self, script_manager:GameplayScriptManager, key:int, duration:int) -> None:
        '''
        key (1-4) is the key the note is for\n
        duration (ms) is how long the note is
        '''

        self.script_manager = script_manager
        self.jth = script_manager.jth
        self.game = script_manager.game
        self.scene = script_manager.scene

        key_x = 360+NOTE_TEXTURE_LENGTH*key
        length = duration * SCROLL_SPEED
        self.key = key
        self.note_duration = duration
        self.tick_needed_bottom = TIME_NEEDED + self.scene.unpaused_ticks
        #Calculate how long the note is visually based off the length
        self.note_length = duration * SCROLL_SPEED
        self.bottom_note = Sprite(self.game, -7, [key_x,0], 'note')
        self.top_note = Sprite(self.game, -7, [key_x, -length], 'note')
        self.middle_rect = DrawbleRect(self.game, -8, [key_x+20, NOTE_TEXTURE_HEIGHT-length],
                                        (NOTE_TEXTURE_LENGTH-40, int(self.note_length)), (255,255,255))
        #Note state
        self.note_failed = False
        self.bottom_note_scored = False
        
        self.bottom_note.draw()
        self.top_note.draw()
        self.middle_rect.draw()
        self.script_manager.note_list[key-1].append(self)

    @override
    def move(self) -> None:
        '''Function that moves the note'''
        self.top_note.pos[1] += SCROLL_SPEED
        self.bottom_note.pos[1] += SCROLL_SPEED
        self.middle_rect.pos[1] += SCROLL_SPEED
        #Missed note
        if self.top_note.pos[1] > VERTICAL_SIZE:
            self.jth.add_to_q(0)
            self.script_manager.miss.play()
            self.q_destroy()
            return
        if self.bottom_note.pos[1] > VERTICAL_SIZE and not self.bottom_note_scored:
            self.bottom_note_scored = True
            self.jth.add_to_q(0)
            self.script_manager.miss.play()

    def judge(self) -> int:
        '''
        Note judgment\n
        Returns judgement score, if the judgement is not in range, return -1\n
        If it is in range, destroy the note
        '''
        #Head already scored
        if self.bottom_note_scored:
            return -1
        #Excellent
        if self._within_range(EXCELLENT_RANGE):
            self.script_manager.hits_300 += 1
            self.bottom_note_scored = True
            return 300
        if self._within_range(GOOD_RANGE):
            self.script_manager.hits_200 += 1
            self.bottom_note_scored = True
            return 200
        if self._within_range(OK_RANGE):
            self.script_manager.hits_100 += 1
            self.bottom_note_scored = True
            return 100
        if self._within_range(BAD_RANGE):
            self.script_manager.hits_50 += 1
            self.bottom_note_scored = True
            return 50
        if self._within_range(MISS_RANGE):
            self.script_manager.miss_0 += 1
            self.bottom_note_scored = True
            return 0
        return -1

    def _within_range(self, range:int) -> bool:
        if self.tick_needed_bottom-range <= self.scene.unpaused_ticks <= self.tick_needed_bottom+range:
            return True
        return False

    def judge_release(self):
        pass

    def q_destroy(self):
        self.scene.destroy_list.append(self)

    def destroy(self):
        self.scene.drawn_list.remove(self.bottom_note.to_send)
        self.scene.drawn_list.remove(self.top_note.to_send)
        self.scene.drawn_list.remove(self.middle_rect.to_send)
        self.script_manager.note_list[self.key-1].remove(self)
