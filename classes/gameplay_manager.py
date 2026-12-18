'''Classes for managers used in gameplay'''
from random import randint
import hashlib
import struct
import lzma
from collections import deque
from typing import TYPE_CHECKING

import pygame

from classes.notes import *
from classes.waits import WaitExtendable, Wait
from classes.scenes import PausableScene
from classes.ui_elements import Text, Sprite, Button
from modules.constants import *

if TYPE_CHECKING:
    from main import GameController
    from pathlib import Path

class GameplayScriptManager():
    def __init__(self, game:GameController) -> None:
        self.scene = game.get_scene()
        assert isinstance(self.scene, PausableScene)
        #init
        self.game = game
        self.jth = JudgementTextHandler(self)

        #sfx
        self.hit = pygame.Sound("assets/sfx/hit.wav")
        self.keypress = pygame.Sound("assets/sfx/keypress.wav")
        self.miss = pygame.Sound("assets/sfx/miss.wav")

        self.hit.set_volume(.1)
        self.keypress.set_volume(.2)
        self.miss.set_volume(.6)

        self.note_list = [[],[],[],[]]
        self.map = [deque(),deque(),deque(),deque()]

        #Score/hits
        self.score_updated = False
        self.note_hit_or_missed = True
        self.score = 0
        self.combo = 0
        self.acc = 0.0
        self.hits_300 = 0
        self.hits_200 = 0
        self.hits_100 = 0
        self.hits_50 = 0
        self.miss_0 = 0

        #Text
        self.score_text = Text(game, "0", (HORIZONTAL_SIZE, 25), 100, font_size=40, origin=(1,0))
        self.acc_text = Text(game, "100.00%", (HORIZONTAL_SIZE, 60), 100, font_size=40, origin=(1,0))
        self.combo_text = Text(game, "0", (0, VERTICAL_SIZE), 100, font_size=100, origin=(0,1))
        self.excellent_text = Text(game, "Excellent", JUDEMENT_TEXT_POS, 10, font_size=120, text_color=(0, 150, 255), origin=(.5,.5))
        self.good_text = Text(game, "Good", JUDEMENT_TEXT_POS, 10, font_size=150, text_color=(34, 139, 34), origin=(.5,.5))
        self.ok_text = Text(game, "OK", JUDEMENT_TEXT_POS, 10, font_size=150, text_color=(175, 225, 175), origin=(.5,.5))
        self.bad_text = Text(game, "Bad", JUDEMENT_TEXT_POS, 10, font_size=150, text_color=(211, 211, 211), origin=(.5,.5))
        self.miss_text = Text(game, "Miss!", JUDEMENT_TEXT_POS, 10, font_size=150, text_color=(255, 0, 0), origin=(.5,.5))

        #Sprites
        self.chart = Sprite(game, -10, (HORIZONTAL_SIZE/2-400, 0), "chart")
        self.judgement_line = Sprite(game, -9, (HORIZONTAL_SIZE/2-400, VERTICAL_SIZE-JUDGEMENT_LINE_HEIGHT), "judgement_line")
        self.hit_lights:list[list[Sprite|WaitExtendable]] = [[Sprite(game, -8.5, (560+200*x, VERTICAL_SIZE-250), "hit_light")] for x in range(4)]

        self.held_notes = [False, False, False, False]
        #Buttons
        self.unpause_button = Button(game, "Return to game", (960, 300), 100, origin=(.5,.5), rect_color=(128,128,128), rect_size=(200,100), on_press=self.unpause)
        self.restart_button = Button(game, "Return to game", (960, 500), 100, origin=(.5,.5), rect_color=(128,128,128), rect_size=(200,100), on_press=self.unpause)
        self.exit_button = Button(game, "Exit", (960, 700), 100, origin=(.5,.5), rect_color=(128,128,128), rect_size=(200,100), on_press=self.stop_game)

    #Button function declaration
    def pause(self):
        assert isinstance(self.scene, PausableScene)
        self.scene.is_paused = True
        self.unpause_button.draw()
        self.restart_button.draw()
        self.exit_button.draw()

    def unpause(self):
        assert isinstance(self.scene, PausableScene)
        self.scene.is_paused = False
        self.unpause_button.stop_draw()
        self.restart_button.stop_draw()
        self.exit_button.stop_draw()

    def stop_game(self):
        assert isinstance(self.scene, PausableScene)
        self.unpause()
        self.game.load_scene("level_selector")

    def enable_hitlight(self, n):
        '''Enables the hitlight'''
        self.hit_lights[n][1].set_time()
        if not self.hit_lights[n][0].is_drawn:
            self.hit_lights[n][0].draw()

    def judge_note(self, lane:int):
        if len(self.note_list[lane]) == 0:
            return

        note = self.note_list[lane][0]
        if isinstance(note, AbstractNote):
            cur_score = note.judge()
            #Handle point scoring
            if cur_score == -1:
                return

            self.note_hit_or_missed = True

            if cur_score == 0:
                self.jth.add_to_q(0)
                self.miss.play()
                self.combo = 0
                return
            #Draws score text
            self.jth.add_to_q(cur_score)
            self.hit.play()

            self.combo += 1
            self.score += cur_score
            self.score_updated = True
            return

    def judge_ln_release(self, lane:int):
        if len(self.note_list[lane]) == 0:
            return

        note = self.note_list[lane][0]
        if not isinstance(note, LongNote):
            return
        #Checks if long note was being held the from before
        result = note.judge_release()
    def calculate_acc(self) -> float:
        #Check for division by 0
        if self.hits_300+self.hits_200+self.hits_100+self.hits_50+self.miss_0 == 0:
            return 100.00
        return 100*(300*self.hits_300+200*self.hits_200+100*self.hits_100+50*self.hits_50)/(300*(self.hits_300+self.hits_200+self.hits_100+self.hits_50+self.miss_0))

    #Just spawns some notes every 3 seconds
    def note_test_wrapper(self):
        random_1 = randint(1,4)
        Note(self, random_1).draw()
        if randint(0,3) == 0:
            while 1:
                random_2 = randint(1,4)
                if random_1 != random_2:
                    LongNote(self, random_2, 10)
                    break

    def map_load_error(self, msg:str):
        print(msg)
        self.game.load_scene("level_selector", {"message":msg})

    def load_map(self, path:Path):
        '''loads a map with the file path'''
        print("Loading map")
        if not path.exists():
            print("Map does not exist")
            self.game.load_scene("level_selector", {"Message":"Map does not exist"})
        else:
            with open(path, "rb") as replay_file:
                file = replay_file.read(7)
                file_version = replay_file.read(1)

                song_name_length = struct.unpack(">H", replay_file.read(2))[0]
                artist_name_length = struct.unpack(">H", replay_file.read(2))[0]
                difficultly_name_length = struct.unpack(">H", replay_file.read(2))[0]

                song_name = replay_file.read(song_name_length)
                artist_name = replay_file.read(artist_name_length)
                difficultly_name = replay_file.read(difficultly_name_length)

                length = struct.unpack(">d", replay_file.read(8))[0]
                bpm = struct.unpack(">d", replay_file.read(8))[0]
                note_amount = struct.unpack(">I", replay_file.read(4))[0]
                ln_amount = struct.unpack(">I", replay_file.read(4))[0]
                
                md5_hash = replay_file.read(16)
                #test hash
                generated_hash = hashlib.md5(song_name+artist_name+difficultly_name)

                if generated_hash.digest() != md5_hash:
                    self.map_load_error("Map info does not match (possibly corrupted)")
                    return

                #data portion
                #put the rest in memory for now (isn't the best but ehh)
                decompressed_data = lzma.decompress(replay_file.read())
                print(decompressed_data.hex())
                data = []

                data_index = 0
                while 1:
                    cur_note = []
                    #Check that data index is in list
                    if len(decompressed_data) <= data_index:
                        break
                    note_pos_and_type = decompressed_data[data_index]
                    print(note_pos_and_type)
                    data_index+=1
                    #Checks that there is enough data remaining for current note
                    if note_pos_and_type >= 128 and len(decompressed_data) < data_index + 16:
                        print(f"LN data {decompressed_data} index {data_index}")
                        self.map_load_error("Not enough data for current note.")
                        return
                    if note_pos_and_type < 128 and len(decompressed_data) < data_index + 8:
                        print(f"normal data {decompressed_data} index {data_index}")
                        self.map_load_error("Not enough data for current note.")
                        return
                    #Appends to list
                    if note_pos_and_type >= 128: #LN:
                        cur_note.append(note_pos_and_type-128)
                        ln_note = struct.unpack(">d>d", decompressed_data[data_index:data_index+16])
                        #Time to frame
                        cur_note.append(round(FPS_CAP*ln_note[0]))
                        #Duration
                        cur_note.append(ln_note[1]-ln_note[0])
                        data_index+=16
                    else: #Normal note
                        cur_note.append(note_pos_and_type)
                        #Time to frame
                        cur_note.append(round(FPS_CAP*struct.unpack(">d", decompressed_data[data_index:data_index+8])[0]))
                        data_index+=8
                    data.append(tuple(cur_note))

                for i in data:
                    if i[0] == 0 or i[0] == 128:
                        self.map[0].append(i)
                    elif i[0] == 1 or i[0] == 129:
                        self.map[1].append(i)
                    elif i[0] == 2 or i[0] == 130:
                        self.map[2].append(i)
                    elif i[0] == 3 or i[0] == 131:
                        self.map[3].append(i)
                    else: #Not a valid note
                        self.map_load_error("Error: Note position is not valid")

                print(f"map {self.map}")

class JudgementTextHandler(Wait):
    '''
    Handles the text that appears when a note is judged.\n
    Has a feature where the note time gets shorter if there's a note hit while the text is on screen
    '''
    #In run(), check if q isn't empty
    #If it is, then set the time to MINIMUM_FRAME -1
    def __init__(self, g_manager:GameplayScriptManager) -> None: 
        self.g_manager = g_manager
        self.game = g_manager.game
        self.scene = self.game.get_scene()
        assert isinstance(self.scene, PausableScene)

        self.q = deque()
        self.to_stop_drawing = -1
        self.needed_time = -1
        self.to_draw = -1
        self.tick = lambda:self.scene.unpaused_ticks #type: ignore
        self.game.global_delta_time_list.append(self)
    def time_passed(self):
        if self.q and self.to_draw == -1:
            self.to_draw = self.q.popleft()
            assert isinstance(self.scene, PausableScene)
            self.needed_time = self.scene.unpaused_ticks + MAXMUM_JUDGEMENT_TEXT_FRAMES*FRAME_FREQUENCY
            if self.to_stop_drawing == -1:
                return True
            return False
        if self.needed_time == -1:
            return False
        if self.q:
            time_to_check = (MINIMUM_JUDGEMENT_TEXT_FRAMES-1)*FRAME_FREQUENCY
            if self.needed_time > time_to_check:
                self.needed_time = time_to_check
                return False
        return super().time_passed()
    def run(self):
        if self.to_stop_drawing == 0:
            self.g_manager.miss_text.stop_draw()
        if self.to_stop_drawing == 50:
            self.g_manager.bad_text.stop_draw()
        if self.to_stop_drawing == 100:
            self.g_manager.ok_text.stop_draw()
        if self.to_stop_drawing == 200:
            self.g_manager.good_text.stop_draw()
        if self.to_stop_drawing == 300:
            self.g_manager.excellent_text.stop_draw()
        self.to_stop_drawing = -1

        if self.to_draw == 0:
            self.g_manager.miss_text.draw()
            self.to_stop_drawing = 0
        elif self.to_draw == 50:
            self.g_manager.bad_text.draw()
            self.to_stop_drawing = 50
        elif self.to_draw == 100:
            self.g_manager.ok_text.draw()
            self.to_stop_drawing = 100
        elif self.to_draw == 200:
            self.g_manager.good_text.draw()
            self.to_stop_drawing = 200
        elif self.to_draw == 300:
            self.g_manager.excellent_text.draw()
            self.to_stop_drawing = 300
        self.to_draw = -1
        self.needed_time = self.scene.unpaused_ticks + MAXMUM_JUDGEMENT_TEXT_FRAMES*FRAME_FREQUENCY
    def add_to_q(self, judgement_value):
        self.q.append(judgement_value)
