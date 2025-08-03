import time
import RPi.GPIO as GPIO
from hal import hal_temp_humidity_sensor as temp_sensor
from hal import hal_usonic as ultrasonic
 

MIN_TEMP = 2.0
MAX_TEMP = 8.0
INACTIVITY_TIMEOUT = 600  
DETECTION_DISTANCE_CM = 100

def get_temperature():
    temperature = temp_sensor.read_temp()
    return temperature 

def read_distance():
    GPIO.output(buzzer, True)
    time.sleep(0.00001)
    GPIO.output(buzzer, False)

    start = time.time()
    stop = time.time()

    while GPIO.input(ultrasonic) == 0:
        start = time.time()
    while GPIO.input(ultrasonic) == 1:
        stop = time.time()

    elapsed = stop - start
    distance = (elapsed * 34300) / 2  # Convert to cm
    return distance

def get_distance():
    distance = read_distance(ultrasonic)
    return distance

def low_power_mode():
    print("→ Entering Low Power Mode")
    GPIO.output(LPM_PIN, GPIO.HIGH)
    GPIO.output(HPM_PIN, GPIO.LOW)

def high_power_mode():
    print("→ Entering High Power Mode")
    GPIO.output(LPM_PIN, GPIO.LOW)
    GPIO.output(HPM_PIN, GPIO.HIGH)

last_activity_time = time.time()

try:
    while True:
        now = time.time()

        temperature = get_temperature()
        distance = get_distance()

        print(f"Temp: {temperature}°C | Distance: {distance}cm")

        if dist < DETECTION_DISTANCE_CM:
            print("[Person detected]")
            last_activity_time = now

        time_since_last_activity = now - last_activity_time

        if time_since_last_activity > INACTIVITY_TIMEOUT and MIN_TEMP <= temp <= MAX_TEMP:
            low_power_mode()
        else:
            high_power_mode()

        time.sleep(5)

finally:
    GPIO.cleanup()