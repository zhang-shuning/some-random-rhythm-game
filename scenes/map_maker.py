'''
Also text based for now.
The plan for the map is to have the file store the timings of the notes, and convert it to ticks when reading the note
The header should include version, song, artist, difficulty name, bpm, with the id being a combination of the 3 in the DB
Header format:
File format ID, version, (song name bytes), song name, (artist name bytes), artist name, (difficulty name bytes) difficulty name,
checksum (song name, artist name, difficulty name hashed together), then data
The data should be stored as note/LN and pos in 1 byte, then the float for time start (and then time end if LN)
'''
from dataclasses import dataclass
from typing import TYPE_CHECKING
import hashlib
import pathlib
import struct
import lzma

import pygame

from classes.scenes import Scene
from classes.ui_elements import Text
from modules.scripts import handle_fblits
from modules.constants import *
from modules.sql_strings import *

if TYPE_CHECKING:
    from main import GameController

INTRO_STRING = '''
This is a (hopefully) temporary text based console.
So far:
exit:  closes the program
back:  goes back to level selector
save:  save file

note: adds a note
args: pos(0-3) time(float) 
ln: adds a long note
args: pos(0-3) time start(float) time end(float)
setup: setup the map so it could actually be saved
args:
'''

@dataclass
class Map():
    song_name:str
    artist_name:str
    difficulty_name:str
    bpm:float
    last_note_time:float
    notes:int
    long_notes:int
    saved:bool = False

def str_fits_in_u_short(n:str):
    if len(n.format("utf-8")) < 2**16-1:
        return True
    return False

class MapMakerScene(Scene):
    def __init__(self, game: GameController) -> None:
        super().__init__(game)
        self.current_map = Map("default", "default", "default", 180, 0, 0, 0)

        self.note_timing_list = [] # (LN/Normal, pos, time start, (time end))

    def run_command(self, command:str):
        args = command.split()
        if len(args) == 0:
            return
        cmd = args[0]
        if cmd == "exit":
            self.game.running = False
        elif cmd == "back":
            self.game.load_scene("level_selector")
        elif cmd == "note":
            try:
                #error handling
                if int(args[1]) not in range(4):
                    self.response.update_and_draw_text("Note slot not in range")
                    return
                if float(args[2]) < 0:
                    self.response.update_and_draw_text("Time is negative")
                    return

                self.note_timing_list.append((0, int(args[1]), float(args[2])))
                self.response.update_and_draw_text("Note added")
                self.current_map.notes += 1
                if self.current_map.last_note_time < float(args[2]):
                    self.current_map.last_note_time = float(args[2])
            except IndexError:
                self.response.update_and_draw_text("IndexError: Likely not enough arguments given")
            except ValueError:
                self.response.update_and_draw_text("ValueError: Note or time likely not right data type")
        elif cmd == 'ln':
            try:
                #error handling
                if int(args[1]) not in range(4):
                    self.response.update_and_draw_text("Note slot not in range")
                    return
                if float(args[2]) < 0:
                    self.response.update_and_draw_text("Time is negative")
                    return
                if float(args[3])-float(args[2]) < 0:
                    self.response.update_and_draw_text("End time is before start time")
                    return

                self.note_timing_list.append((0, int(args[1])+128, float(args[2]), float(args[3])))
                self.response.update_and_draw_text("Note added")

                self.current_map.long_notes += 1
                if self.current_map.last_note_time < float(args[3]):
                    self.current_map.last_note_time = float(args[3])
            except IndexError:
                self.response.update_and_draw_text("IndexError: Likely not enough arguments given")
            except ValueError:
                self.response.update_and_draw_text("ValueError: Note or time likely not right data type")
        elif cmd == 'save':
            self.note_timing_list.sort(key=lambda x:x[2])
            print(self.note_timing_list)
            self.save_map()
        else:
            self.response.update_and_draw_text("")

    def handle_event(self,event:pygame.Event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if DEBUG:
                self.mouse_text.update_and_draw_text(f"{pygame.mouse.get_pos()}")
                print(f"mouse pos {pygame.mouse.get_pos()}")
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.load_scene("level_selector")
            elif event.key == pygame.K_BACKSPACE and (event.mod & pygame.KMOD_CTRL):
                self.text_box.update_and_draw_text("")
            elif event.key == pygame.K_BACKSPACE:
                self.text_box.update_and_draw_text(self.text_box.text[:-1])
            elif event.key == pygame.K_RETURN:
                self.run_command(self.text_box.text)
                self.text_box.update_and_draw_text("")
        elif event.type == pygame.TEXTINPUT:
            self.text_box.update_and_draw_text(self.text_box.text + event.text)

    def render(self,screen):
        screen.fill((0,100,152))
        screen.fblits(handle_fblits(self.drawn_list))

    def scene_init(self):
        self.mouse_text = Text(self.game, "", (HORIZONTAL_SIZE-500,0), 100)
        self.intro_text = Text(self.game, INTRO_STRING, (0,0), 10, 30)
        self.text_box = Text(self.game, "", (700, 25), 10)
        self.response = Text(self.game, "", (0, 900), 10, font_size=60)
        self.intro_text.draw()

    def save_map(self):
        #Ensure all strings don't go over the max length for u16
        if not str_fits_in_u_short(self.current_map.song_name):
            self.response.update_and_draw_text("The song name is too long (max 65535)")
            return
        if not str_fits_in_u_short(self.current_map.artist_name):
            self.response.update_and_draw_text("The artist name is too long (max 65535)")
            return
        if not str_fits_in_u_short(self.current_map.difficulty_name):
            self.response.update_and_draw_text("The difficulty name is too long (max 65535)")
            return

        pathlib.Path("maps").mkdir(exist_ok=True)
        file_name = f"{self.current_map.artist_name} - {self.current_map.song_name} ({self.current_map.difficulty_name}).rgmap"
        file_path = pathlib.Path("maps") / file_name
        byte_list = bytearray(b"RGMap\032\n")

        #Version number
        byte_list += struct.pack(">b", 1)

        #Lengths for strings
        byte_list += struct.pack(">H", len(self.current_map.song_name.encode("utf-8")))
        byte_list += struct.pack(">H", len(self.current_map.artist_name.encode("utf-8")))
        byte_list += struct.pack(">H", len(self.current_map.difficulty_name.encode("utf-8")))

        #String of song/artist/difficulty name
        byte_list += self.current_map.song_name.encode("utf-8")
        byte_list += self.current_map.artist_name.encode("utf-8")
        byte_list += self.current_map.difficulty_name.encode("utf-8")

        #Length/BPM
        byte_list += struct.pack(">d", self.current_map.last_note_time)
        byte_list += struct.pack(">d", self.current_map.bpm)
        byte_list += struct.pack(">I", self.current_map.notes)
        byte_list += struct.pack(">I", self.current_map.long_notes)

        #Adds a checksum
        byte_list += hashlib.md5((self.current_map.artist_name+self.current_map.song_name+self.current_map.difficulty_name).encode("utf-8")).digest()

        #Whether a note is stored as a long note or normal note is stored by the leftmost bit (+128)
        note_data = bytearray()
        for i in self.note_timing_list:
            #Data is compressed with lzma for compression
            #Compression speed is fine because even with a long map, it is still gonna be in kb
            if i[0] == 1: # long note
                note_data += struct.pack(">b", 128 + i[1])
                note_data += struct.pack(">d", i[2])
                note_data += struct.pack(">d", i[3])
            else:
                note_data += struct.pack(">b", i[1])
                note_data += struct.pack(">d", i[2])
        byte_list += lzma.compress(note_data)

        cursor = self.game.scores_db.cursor()
        #Map treated as same if song, difficulty and artist are the same
        difficulty_info = (self.current_map.song_name, self.current_map.difficulty_name,
                        self.current_map.artist_name)
        map_info = (self.current_map.last_note_time,
                self.current_map.bpm, self.current_map.notes,self.current_map.long_notes)
        cursor.execute(CHECK_IF_MAP_EXISTS_SQL, difficulty_info)
        result = cursor.fetchone()
        print(f"fetchone {result}")

        if result[0] == 0:
            #Map does not exist
            print(f"store map {difficulty_info + map_info}")
            self.game.scores_db.execute(STORE_MAP_SQL, difficulty_info + map_info)
            self.game.scores_db.commit()
        else:
            #Map already exists
            print(f"edit map {map_info + difficulty_info}")
            self.game.scores_db.execute(EDIT_MAP_SQL, map_info + difficulty_info)
            self.game.scores_db.commit()

        with open(file_path, 'wb') as f:
            f.write(byte_list)
