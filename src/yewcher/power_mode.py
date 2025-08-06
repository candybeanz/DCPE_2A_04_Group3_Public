import time
import RPi.GPIO as GPIO
from hal import hal_temp_humidity_sensor as temp_sensor
from hal import hal_lcd as LCD
from hal import adc as ldr

MIN_TEMP = 2.0
MAX_TEMP = 8.0
INACTIVITY_TIMEOUT = 600  
THRESHOLD = 4000

def get_temperature():
    temperature = temp_sensor.read_temp()
    return temperature 

def detect_person_with_ldr():

    count = 0

    GPIO.output(ldr, False)
    time.sleep(0.1)

    while GPIO.input(ldr) == GPIO.LOW:
        count += 1

    return count

def low_power_mode():
    print("→ Entering Low Power Mode")
    GPIO.output(LCD.lcdbacklight(0))

def high_power_mode():
    print("→ Entering High Power Mode")
    GPIO.output(LCD.lcdbacklight(1))

last_activity_time = time.time()

count = detect_person_with_ldr()

try:
    while True:
        now = time.time()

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