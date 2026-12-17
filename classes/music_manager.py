'''Contains functions for managing the song'''
from typing import TYPE_CHECKING, Any
import tkinter
from tkinter import filedialog

import pygame

if TYPE_CHECKING:
    from main import GameController

class MusicManager():
    def __init__(self) -> None:
        self.offset = 0 #offset is time not skipped/not counted from mixer time
        self.volume = .1
        
    def get_song(self, title="Select a File"):
        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        filename = filedialog.askopenfilename(initialdir = "/",
                                          title = title,
                                          filetypes = (("MP3 Files",
                                                        "*.mp3*"),
                                                       ("all files",
                                                        "*.*")))
        root.destroy()
        return filename

    def rewind(self, rewind_sec:float):
        cur_time = (pygame.mixer.music.get_pos() - self.offset)/1000 - rewind_sec
        if cur_time < 0:
            self.offset = pygame.mixer.music.get_pos()
            cur_time = 0
        else:
            self.offset -= rewind_sec
        print(f"cur time {cur_time}, offset {self.offset}, thing {pygame.mixer.music.get_pos()}")
        pygame.mixer.music.set_pos(cur_time)

    def forwards(self, forwards_sec:float):
        cur_time = (pygame.mixer.music.get_pos() - self.offset)/1000 + forwards_sec
        self.offset += forwards_sec
        print(f"cur time {cur_time}, offset {self.offset}, thing {pygame.mixer.music.get_pos()}")
        pygame.mixer.music.set_pos(cur_time)

    def stop(self):
        self.time = 0
        pygame.mixer.music.stop()

    def start(self):
        pygame.mixer.music.play()

    def restart(self):
        self.stop()
        self.start()

    def load_song(self, path):
        pygame.mixer.music.load(path)

    def unload_song(self):
        pygame.mixer.music.unload()

    def set_volume(self, volume):
        pygame.mixer.music.set_volume(volume)
