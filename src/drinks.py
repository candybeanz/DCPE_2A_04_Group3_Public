from get_keypad_value import shared_keypad_queue
from hal import hal_lcd as LCD
import time

# Map drink names to (price, drink_id) from your DB
# Make sure drink_id matches your website's Drinks table
DRINKS = {
    "Coke":      (1.20, 1),
    "Green Tea": (1.50, 2),
    "Sprite":    (1.20, 3),
    "Water":     (1.00, 4)
}

def drink_menu():
    lcd = LCD.lcd()
    lcd.lcd_clear()

    drink_keys = list(DRINKS.keys())
    current_index = 0

    # Display first drink
    lcd.lcd_display_string(drink_keys[current_index], 1)
    lcd.lcd_display_string(f"Price: ${DRINKS[drink_keys[current_index]][0]:.2f}", 2)

    while True:
        key = shared_keypad_queue.get()

        if key == 3:  # Next drink
            current_index = (current_index + 1) % len(drink_keys)
            lcd.lcd_clear()
            lcd.lcd_display_string(drink_keys[current_index], 1)
            lcd.lcd_display_string(f"Price: ${DRINKS[drink_keys[current_index]][0]:.2f}", 2)

        elif key == "#":  # Confirm selection
            selected_drink = drink_keys[current_index]
            selected_price, drink_id = DRINKS[selected_drink]
            lcd.lcd_clear()
            lcd.lcd_display_string("Selected:", 1)
            lcd.lcd_display_string(f"{selected_drink} ${selected_price:.2f}", 2)
            time.sleep(2)
            return selected_drink, selected_price, drink_id

        elif key == 0:  # Cancel
            lcd.lcd_clear()
            return None, None, None
