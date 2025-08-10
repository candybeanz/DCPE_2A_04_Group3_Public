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

from hal import hal_usonic as usonic

import rfid_qr 

import requests

SERVER_URL = "http://0.0.0.0:5000"  # Change to your web server IP



usonic.init()



disable_capture_flag = False



def clear_keypad_queue():
    try:
        while True:
            shared_keypad_queue.get_nowait()
    except queue.Empty:
        pass


def key_pressed(key):
    shared_keypad_queue.put(key)


def try_purchase(drink_id):
    try:
        r = requests.post(
            f"{SERVER_URL}/api/purchase",
            json={"drink_id": drink_id},
            timeout=5
        )
        if r.status_code == 200:
            return True, r.json()
        return False, r.json()
    except Exception as e:
        return False, {"error": str(e)}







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
        lcd.lcd_clear()
        keypad.init(key_pressed)
        keypad_thread = Thread(target=keypad.get_key)
        keypad_thread.daemon = True
        keypad_thread.start()

        sensor_val = usonic.get_distance()
        print(f"Distance: {sensor_val:.1f} cm")
        lcd.lcd_display_string("Please select", 1)
        time.sleep(3)
        lcd.lcd_clear()

        lcd.lcd_display_string("Drink collection",1)
        lcd.lcd_display_string("Drink selection",2)
        time.sleep(1)

        print("wait for key")
        keyvalue= shared_keypad_queue.get()
        print("key value ", keyvalue)
        if sensor_val > 20:
            alarm()
        else:

            if keyvalue == 1:
                lcd.lcd_clear()
                rfid_qr.handle_qr_payment(lcd)
                time.sleep(2)
                clear_keypad_queue()

            elif keyvalue == 2:
                lcd.lcd_clear()
                lcd.lcd_display_string("Press 3 to cycle", 1)
                lcd.lcd_display_string("Press # to select", 2)
                time.sleep(3)
                lcd.lcd_clear()   
                selected_drink, selected_price, drink_id = drinks.drink_menu()
                if selected_drink is None:
                    continue

                ok, payload = try_purchase(drink_id)

                if not ok:
                    lcd.lcd_clear()
                    if payload.get("error") == "out_of_stock":
                        lcd.lcd_display_string("Out of stock!", 1)
                        lcd.lcd_display_string(f"Rem: {payload.get('remaining', 0)}", 2)
                    else:
                        lcd.lcd_display_string("Error:", 1)
                        lcd.lcd_display_string(str(payload.get("error")), 2)
                    time.sleep(3)

                    continue

                # Success — website DB already decremented
                lcd.lcd_clear()
                lcd.lcd_display_string(f"Drink: {selected_drink}", 1)
                lcd.lcd_display_string(f"Price: ${selected_price:.2f}", 2)
                rfid_qr.main()

                # After successful payment & vend
                time.sleep(3)
                clear_keypad_queue()



    






















if __name__ == '__main__':
    main()
   

