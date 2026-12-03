import pathlib
import struct
import lzma
from typing import TYPE_CHECKING

import pygame

from scenes.gameplay_scripts import *
from modules.scripts import handle_fblits
from modules.classes import Wait, WaitExtendable, PausableScene

if TYPE_CHECKING:
    from main import GameController

class GameplayScene(PausableScene):
    def handle_event(self, event: pygame.Event):
        if event.type == pygame.QUIT:
            #I shouldn't need any cleanup after quit, so I should be able to keep this
            #For all scenes
            self.game.running = False
        if event.type == pygame.KEYDOWN:
            if self.unpaused_ticks > 2**32-1:
                print("time too long")
                self.game.load_scene("map_selector")
            if event.key == pygame.K_ESCAPE:
                self.game.running = False
            if event.key == pygame.K_d:
                self.gameplay_objects.judge_note(0)
                self.gameplay_objects.keypress.play()
                self.gameplay_objects.held_notes[0] = True
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 0))
            elif event.key == pygame.K_f:
                self.gameplay_objects.judge_note(1)
                self.gameplay_objects.keypress.play()
                self.gameplay_objects.held_notes[1] = True
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 1))
            elif event.key == pygame.K_j:
                self.gameplay_objects.judge_note(2)
                self.gameplay_objects.keypress.play()
                self.gameplay_objects.held_notes[2] = True
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 2))
            elif event.key == pygame.K_k:
                self.gameplay_objects.judge_note(3)
                self.gameplay_objects.keypress.play()
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 3))
                self.gameplay_objects.held_notes[3] = True
            elif event.key == pygame.K_z:
                self.save_replay()
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_d:
                self.gameplay_objects.judge_ln_release(0)
                self.gameplay_objects.held_notes[0] = False
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 4))
            elif event.key == pygame.K_f:
                self.gameplay_objects.judge_ln_release(1)
                self.gameplay_objects.held_notes[1] = False
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 5))
            elif event.key == pygame.K_j:
                self.gameplay_objects.judge_ln_release(2)
                self.gameplay_objects.held_notes[2] = False
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 6))
            elif event.key == pygame.K_k:
                self.gameplay_objects.judge_ln_release(3)
                self.gameplay_objects.held_notes[3] = False
                self.input_array += (struct.pack(">ib", self.unpaused_ticks, 7))
            if event.key == pygame.K_1:
                if not self.is_paused:
                    self.gameplay_objects.pause()
                else:
                    self.gameplay_objects.unpause()

    def pre_render(self):
        for i in self.delta_time_list:
            if i.time_passed():
                i.run()
        for note_list in self.gameplay_objects.map:
            if len(note_list) == 0:
                continue
            if note_list[0][1] <= TIME_NEEDED + self.unpaused_ticks:
                print(note_list[0][1])
                #Normal note
                if note_list[0][0] < 128:
                    Note(self.gameplay_objects, note_list[0][0]+1).draw()
                #LN
                else:
                    LongNote(self.gameplay_objects, note_list[0][0]-128+1, note_list[0][2])
                note_list.popleft()

    def render(self, screen):
        if self.unpaused_ticks % FRAME_FREQUENCY == 0 or (self.is_paused and self.game.ticks % FRAME_FREQUENCY == 0):
            #Ensures that it still runs even if the game is paused
            #Clear screen
            screen.fill((100,0,0))
            #Update score
            if self.gameplay_objects.score_updated:
                self.gameplay_objects.score_text.update_and_draw_text(f"{self.gameplay_objects.score}")
                self.gameplay_objects.score_updated = False
            if self.gameplay_objects.note_hit_or_missed:
                self.gameplay_objects.combo_text.update_and_draw_text(f"{self.gameplay_objects.combo}")
                self.acc = self.gameplay_objects.calculate_acc()
                self.gameplay_objects.acc_text.update_and_draw_text(f"{self.gameplay_objects.acc:.2f}%")
                self.gameplay_objects.note_hit_or_missed = False
            #handle hitlights

            for i in enumerate(self.gameplay_objects.held_notes):
                if i[1]:
                    self.gameplay_objects.enable_hitlight(i[0])

            #Draw screen
            screen.fblits(handle_fblits(self.drawn_list))
            #Move notes
            if not self.is_paused:
                for note_row in self.gameplay_objects.note_list:
                    for note in note_row:
                        note.move()

            for i in self.destroy_list:
                i.destroy()
            self.destroy_list.clear()

    def scene_init(self):
        self.input_array = bytearray()
        self.gameplay_objects = GameplayScriptManager(self.game)
        self.gameplay_objects.score_text.draw()
        self.gameplay_objects.acc_text.draw()
        self.gameplay_objects.combo_text.draw()
        self.gameplay_objects.chart.draw()
        self.gameplay_objects.judgement_line.draw()

        _map = self.args.get('map')
        if _map == None:
            self.gameplay_objects.note_test_wrapper()
            Wait(self.game, 1, self.gameplay_objects.note_test_wrapper, repeats=True, use_unpaused_ticks=True)
        else:
            assert isinstance(_map, str)
            self.gameplay_objects.load_map(pathlib.Path(_map))
        for i in self.gameplay_objects.hit_lights:
            #some janky code
            #basically, i[0] is the light sprite, i[1] is the wait object that automatically turns off the hitlight in the list
            i.append(WaitExtendable(self.game, HITLIGHT_DISABLE_TIME, i[0].stop_draw, use_unpaused_ticks=True)) # type: ignore

    def make_replay_bytearray(self) -> bytearray:
        '''Returns a bytearray containing the binary data for the replay'''
        #Header
        #ID
        byte_list = bytearray(b"RPLY\032\n")
        #Version number
        byte_list.append(1)

        #The fps cap and tps cap should never be this high
        if FPS_CAP > 2**32-1:
            raise ValueError("FPS cap is too big")
        if TPS_CAP > 2**32-1:
            raise ValueError("TPS cap is too big")
        #FPS cap and TPS cap
        byte_list += struct.pack(">ii", FPS_CAP, TPS_CAP)

        #LZMA compression
        #Each input is 5 bytes, which leads to a couple kb at most
        #So a compression-heavy algorithm shouldn't be too slow
        byte_list += lzma.compress(self.input_array)
        return byte_list

    def save_replay(self):
        pathlib.Path("replays").mkdir(exist_ok=True)
        with open(pathlib.Path("replays/latest.replay"), 'wb') as f:
            f.write(self.make_replay_bytearray())
