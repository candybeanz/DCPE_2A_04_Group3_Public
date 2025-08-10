import time
from hal import hal_lcd as LCD
from hal import hal_rfid_reader as rfid_reader
from hal import hal_dc_motor as dc_motor
from hal import hal_keypad as keypad
from threading import Thread
import queue
import RPi.GPIO as GPIO
import qrscan
import main_menu

from get_keypad_value import shared_keypad_queue

shared_keypad_queue = queue.Queue()

def key_pressed(key):
    shared_keypad_queue.put(key)

# REQ-05: Main menu display
def show_main_menu(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("1. RFID", 1)
    lcd.lcd_display_string("2. QR/Barcode", 2)

# REQ-08, REQ-10, REQ-11: Successful payment handling
def handle_payment_success(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("Payment Done.", 1)
    lcd.lcd_display_string("Dispensing Drink...", 2)
    
    time.sleep(2)

    # REQ-10: Activate DC motor
    dc_motor.set_motor_speed(50)
    time.sleep(3)
    dc_motor.set_motor_speed(0)

    # REQ-11: Completion message
    lcd.lcd_clear()
    lcd.lcd_display_string("Drink Ready.", 1)
    lcd.lcd_display_string("Thank You!", 2)
    time.sleep(3)

# REQ-09: Failed payment handling
def handle_payment_failure(lcd, message="Payment Failed."):
    lcd.lcd_clear()
    lcd.lcd_display_string(message, 1)
    lcd.lcd_display_string("Please Try Again.", 2)
    time.sleep(3)

# REQ-06: RFID payment handler
def handle_rfid_payment(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("Scan RFID Card", 1)
    reader= rfid_reader.init()
    time.sleep(1)

    id = reader.read_id_no_block()
    print("RFID ID read:", id)
    id = str(id)

    time.sleep(2)

    if id == "None" :
        lcd.lcd_clear()
        time.sleep(2)
        handle_payment_success(lcd)
        return id

    time.sleep(2)


def handle_qr_payment(lcd):
    qrscan.capture_qr_code()
    handle_payment_success(lcd)
    

def main():
    lcd = LCD.lcd()
    lcd.lcd_clear()

    reader = rfid_reader.init()
    dc_motor.init()

    keypad.init(key_pressed)
    keypad_thread = Thread(target=keypad.get_key)
    keypad_thread.start()

    while True:
        # REQ-05: Main menu
        show_main_menu(lcd)

        key = shared_keypad_queue.get()
        main_menu.clear_keypad_queue()

        if key == 1:
            # REQ-06: RFID payment
            handle_rfid_payment(lcd)
            time.sleep(2)
            lcd.lcd_clear()
            GPIO.cleanup(23)

            return
        
        elif key == 2:
            
            handle_qr_payment(lcd)
            time.sleep(2)
            lcd.lcd_clear()
            GPIO.cleanup(23)


            return



        
        else:
            lcd.lcd_clear()
            lcd.lcd_display_string("Invalid Option", 1)
            time.sleep(2)

        

if __name__ == '__main__':
    main()
