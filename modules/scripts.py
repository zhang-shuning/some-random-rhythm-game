'''This file includes functions that are important to make stuff appear on screen'''

def handle_fblits(drawn_list:list):
    '''Updates fblits list from the drawn list'''
    drawn_list.sort(key=lambda x:x[2])
    fblits_list = []
    for i in drawn_list:
        for surface in i[0]:
            fblits_list.append((surface, i[1]))
    return fblits_list

#if __name__ == "__main__":
    #load_images()
