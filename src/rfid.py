import time
from hal import hal_lcd as LCD
from hal import hal_rfid_reader as rfid_reader
from hal import hal_dc_motor as dc_motor
from hal import hal_keypad as keypad
from threading import Thread
import queue

shared_keypad_queue = queue.Queue()

def key_pressed(key):
    shared_keypad_queue.put(key)

# function to show the main menu (REQ-05)
def show_main_menu(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("1. RFID", 1)
    lcd.lcd_display_string("Select Method", 2)

# handle payment success (REQ-08,REQ-10,REQ-11)
def handle_payment_success(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("Payment Done.", 1)
    lcd.lcd_display_string("Dispensing Drink...", 2)
    time.sleep(2)

    # REQ-10: trigger DC motor
    dc_motor.set_motor_speed(50)
    time.sleep(3)
    dc_motor.set_motor_speed(0)

    # REQ-11: after dispensing
    lcd.lcd_clear()
    lcd.lcd_display_string("Drink Ready.", 1)
    lcd.lcd_display_string("Thank You!", 2)
    time.sleep(3)

# handle payment failure (REQ-09)
def handle_payment_failure(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("Payment Failed.", 1)
    lcd.lcd_display_string("Please Try Again.", 2)
    time.sleep(3)

def main():
    lcd = LCD.lcd()
    lcd.lcd_clear()

    reader = rfid_reader.init()
    dc_motor.init()
    keypad.init(key_pressed)

    keypad_thread = Thread(target=keypad.get_key)
    keypad_thread.start()

    while True:
        show_main_menu(lcd)

        key = shared_keypad_queue.get()

        if key == 1:
            # REQ-06: handle RFID payment
            lcd.lcd_clear()
            lcd.lcd_display_string("Scan RFID Card", 1)

            rfid_id = reader.read_id_no_block()
            time.sleep(1)

            if rfid_id != "None":
                handle_payment_success(lcd)
            else:
                handle_payment_failure(lcd)

        else:
            lcd.lcd_clear()
            lcd.lcd_display_string("Invalid Option", 1)
            time.sleep(2)

if __name__ == '__main__':
    main()
>>>>>>> junwei
