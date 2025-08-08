import time
import RPi.GPIO as GPIO
from hal import hal_temp_humidity_sensor as temp_sensor
from hal import hal_lcd as LCD
from hal import hal_adc as ldr

MIN_TEMP = 2.0
MAX_TEMP = 8.0
INACTIVITY_TIMEOUT = 600  
THRESHOLD = 4000
ldr_value = ldr.read_adc()

def get_temperature():
    temperature = temp_sensor.read_temp()
    return temperature 

def detect_person_with_ldr():

    count = 0
    start = time.time()
    while GPIO.input(ldr_value) == GPIO.LOW:
        count += 1
        if time.time() - start > 1:
            break
    return count

def low_power_mode():
    print("→ Entering Low Power Mode")
    LCD.lcdbacklight(0)

def high_power_mode():
    print("→ Entering High Power Mode")
    LCD.lcdbacklight(1)

last_activity_time = time.time()

def main():   
    try:
        while True:
            now = time.time()
            count = detect_person_with_ldr()
            temperature = get_temperature()

            print(f"Temp: {temperature}°C")
            if count > THRESHOLD:
                print("[Person detected]")
                last_activity_time = now

            time_since_last_activity = now - last_activity_time

            if time_since_last_activity > INACTIVITY_TIMEOUT and MIN_TEMP <= temperature <= MAX_TEMP:
                low_power_mode()
            else:
                high_power_mode()

            time.sleep(5)

    finally:
        GPIO.cleanup()

if __name__ == "__main__":
    main()