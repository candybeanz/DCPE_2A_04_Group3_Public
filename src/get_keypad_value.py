
import queue

shared_keypad_queue = queue.Queue()

def key_pressed(key):
    shared_keypad_queue.put(key)