from hal import hal_rfid_reader as rfid_reader
from hal import hal_lcd as LCD
from hal import hal_buzzer as buzzer
import time

def rfid_payment(timeout=10):  # timeout in seconds
    lcd = LCD.lcd()
    lcd.lcd_clear()
    buzzer.init()
    reader = rfid_reader.init()

    lcd.lcd_display_string("Tap card to pay", 1)

    start_time = time.time()
    id = None

    # Wait for card until timeout
    while time.time() - start_time < timeout:
        id = reader.read_id_no_block()
        if id is not None:
            id = str(id)
            lcd.lcd_clear()
            lcd.lcd_display_string("Payment Success", 1)
            lcd.lcd_display_string(id, 2)
            buzzer.beep(0.2, 0.2, 1)
            time.sleep(2)

        time.sleep(0.2)  # avoid spamming the loop

    # If no card is detected
    lcd.lcd_clear()
    lcd.lcd_display_string("Payment Failed", 1)
    lcd.lcd_display_string("No Card Found", 2)
    time.sleep(2)
    return None