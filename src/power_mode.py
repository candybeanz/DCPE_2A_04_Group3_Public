import time
import RPi.GPIO as GPIO
from hal import hal_lcd as LCD
from hal import hal_adc as ldr

INACTIVITY_TIMEOUT = 600  
LDR_THRESHOLD = 800
COUNT_THRESHOLD = 50
ldr.init()
lcd = LCD.lcd()
ldr_value = ldr.get_adc_value(adcnum=0)

def detect_person_with_ldr():
    count = 0
    start = time.time()
    while True:
        value = ldr.get_adc_value(0)
        print(f"LDR value: {value}") 
        if value < LDR_THRESHOLD:
            count += 1
        if time.time() - start > 1:
            break
    return count

def low_power_mode():
    global current_mode
    if current_mode != "low":
        print("Entering Low Power Mode")
        lcd.backlight(0)
        current_mode = "low"

def high_power_mode():
    global current_mode
    if current_mode != "high":
        print("Entering High Power Mode")
        lcd.backlight(1)
        current_mode = "high"

current_mode = None
last_activity_time = time.time()

def main():   
    try:
        while True:
            now = time.time()
            count = detect_person_with_ldr()
            
            if count > COUNT_THRESHOLD:
                print("[Person detected]")
                last_activity_time = now
            else:
                print("[No Person detected]")

            time_since_last_activity = now - last_activity_time

            if time_since_last_activity > INACTIVITY_TIMEOUT:
                low_power_mode()
            else:
                high_power_mode()

            time.sleep(5)

    finally:
        GPIO.cleanup()

if __name__ == "__main__":
    main()