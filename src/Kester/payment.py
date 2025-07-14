from get_keypad_value import shared_keypad_queue
from hal import hal_lcd as LCD
import time
import rfid

def method():
    lcd = LCD.lcd()
    lcd.lcd_clear()

    lcd.lcd_display_string("1. RFID", 1)
    lcd.lcd_display_string("2. QR/Barcode", 2)

    while True:
        key = shared_keypad_queue.get()

        if key == 1:
            lcd.lcd_clear()
            rfid.rfid_payment()


        elif key == 2: 
           
            lcd.lcd_clear()
            lcd.lcd_display_string("", 1)
            lcd.lcd_display_string(, 2)
            time.sleep(2)
            



