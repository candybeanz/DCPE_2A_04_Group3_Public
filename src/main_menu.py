import time
from threading import Thread
import queue
import threading

from hal import hal_lcd as LCD
from hal import hal_keypad as keypad

import drinks

from get_keypad_value import shared_keypad_queue

from intrusion_alarm import alarm

from hal import hal_servo as servo

servo.init()
servo.set_servo_position(0) 


disable_capture_flag = False

def monitor_intrusion():
    while True:
        alarm()

intrusion_thread = threading.Thread(target=monitor_intrusion)
intrusion_thread.daemon = True  
intrusion_thread.start()

def key_pressed(key):
    global disable_capture_flag

   
    if key == "*":
        key_sequence = "*"  
    elif key == "9":
        key_sequence += "9"  
    elif key == "8":
        key_sequence += "8"  

    
    if key_sequence == "*98":
        disable_capture_flag = not disable_capture_flag
        print(f"Capture disabled: {disable_capture_flag}")
        key_sequence = ""



def move_servo(position):
    """Move servo to the given position (repeat to ensure it registers)."""
    for _ in range(3):
        servo.set_servo_position(position)
        time.sleep(0.1)


def main():
    drink=""
    selected_drink=""
    selected_price=0

    lcd = LCD.lcd()
    lcd.lcd_clear()
    
    keypad.init(key_pressed)
    keypad_thread = Thread(target=keypad.get_key)
    keypad_thread.start()

    lcd.lcd_display_string("Mini-Project", 1)
    time.sleep(2)
    lcd.lcd_clear()

    

    while True:
        lcd.lcd_display_string("Please select", 1)
        time.sleep(3)
        lcd.lcd_clear()

        lcd.lcd_display_string("Drink collection",1)
        lcd.lcd_display_string("Drink selection",2)
        time.sleep(1)

        print("wait for key")
        keyvalue= shared_keypad_queue.get()
        print("key value ", keyvalue)
            

        if keyvalue == 1:
            lcd.lcd_clear()
            lcd.lcd_display_string("1. QR", 1)
            lcd.lcd_display_string("2. Barcode", 2)
            time.sleep(2)

        elif keyvalue == 2:
            lcd.lcd_clear()
            lcd.lcd_display_string("Press 2 to cycle", 1)
            lcd.lcd_display_string("Press # to select", 2)
            time.sleep(3)
            lcd.lcd_clear()   
            selected_drink, selected_price = drinks.drink_menu() 
            if selected_drink is None:
                continue
            lcd.lcd_clear()
            lcd.lcd_display_string(f"Drink: {selected_drink}", 1) # Display selected drink and price
            lcd.lcd_display_string(f"Price: ${selected_price:.2f}", 2)
            time.sleep(3)

    






















if __name__ == '__main__':
    main()
   

