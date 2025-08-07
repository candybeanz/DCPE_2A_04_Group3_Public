from get_keypad_value import shared_keypad_queue
from hal import hal_lcd as LCD
import time



def drink_menu():
    lcd = LCD.lcd()
    lcd.lcd_clear()

    
    
   

    drinks = {"Coke": 1.20,"Green Tea":1.50,"Sprite":1.20,"Water":1.00}
    drink_keys=list(drinks.keys())
    current_index = 0

    lcd.lcd_display_string(drink_keys[current_index], 1)
    lcd.lcd_display_string(f"Price: ${drinks[drink_keys[current_index]]}", 2)

    while True:
        key = shared_keypad_queue.get()

        if key == 2:  # Next drink
            current_index = (current_index + 1) % len(drink_keys)
            lcd.lcd_clear()
            lcd.lcd_display_string(drink_keys[current_index], 1)
            lcd.lcd_display_string(f"Price: ${drinks[drink_keys[current_index]]}", 2)

        elif key == "#":  # Confirm selection
            selected_drink = drink_keys[current_index]
            selected_price = drinks[selected_drink]
            lcd.lcd_clear()
            lcd.lcd_display_string("Selected:", 1)
            lcd.lcd_display_string(f"{selected_drink} {selected_price}", 2)
            time.sleep(2)
            return selected_drink, selected_price
        elif key == 0:
            lcd.lcd_clear()
            return None, None