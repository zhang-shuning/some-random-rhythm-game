'''Functions to save and load settings'''
from enum import Enum, auto

class Settings(Enum):
    MUSICVOLUME = auto()
    SFXVOLUME = auto()

def save_settings() -> None:
    '''Saves settings to file'''

def load_settings() -> dict[str,int]:
    '''Returns a dict with the settings'''
    return dict()