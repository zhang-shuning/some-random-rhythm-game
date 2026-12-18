'''Contains functions for managing the song'''
from typing import TYPE_CHECKING, Any
import tkinter
from tkinter import filedialog

import pygame

class MusicManager():
    def __init__(self) -> None:
        self.offset = 0 #offset is time not skipped/not counted from mixer time
        self.loop = False
        self.volume = .1
        pygame.mixer.music.set_endevent(pygame.event.custom_type())
        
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

    def get_timestamp(self):
        return (pygame.mixer.music.get_pos() + self.offset) / 1000

    def rewind(self, rewind_sec:float):
        if not pygame.mixer.music.get_busy():
            return
        time = self.get_timestamp() - rewind_sec
        if time < 0:
            self.offset = -pygame.mixer.music.get_pos()
            time = 0
        else:
            self.offset -= rewind_sec*1000
        #print(f"cur time {time}, offset {self.offset}, thing {pygame.mixer.music.get_pos()}")
        pygame.mixer.music.set_pos(time)

    def forwards(self, forwards_sec:float):
        if not pygame.mixer.music.get_busy():
            return
        cur_time = self.get_timestamp() + forwards_sec
        self.offset += forwards_sec*1000
        #print(f"cur time {cur_time}, offset {self.offset}, thing {pygame.mixer.music.get_pos()}")
        pygame.mixer.music.set_pos(cur_time)

    def stop(self):
        pygame.mixer.music.stop()

    def start(self):
        pygame.mixer.music.play()

    def restart(self):
        '''Restarts the song, and resets the offset'''
        self.stop()
        self.start()
        self.offset = 0

    def load_song(self, path):
        pygame.mixer.music.load(path)

    def unload_song(self):
        pygame.mixer.music.unload()

    def set_volume(self, volume):
        pygame.mixer.music.set_volume(volume)

    def set_loop(self, value:bool):
        self.loop = value

if __name__ == "__main__":
    from time import sleep
    pygame.init()
    man = MusicManager()
    print(pygame.mixer.music.get_busy())
    man.load_song(r"C:\Users\shuning\Desktop\Python\some-random-rhythm-game\maps\Otis McDonald - Scarlet Fire.mp3")
    man.start()
    #pygame.mixer.music.set_pos(100000000000)
    man.restart()
    while 1:
        print(pygame.mixer.music.get_busy(), pygame.mixer.get_busy())
        sleep(2)
        man.rewind(3)
        if man.offset < -10000:
            man.stop()
        a = pygame.event.get()
        if a:
            print(a)
