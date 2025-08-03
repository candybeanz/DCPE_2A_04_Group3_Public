import time
import RPi.GPIO as GPIO
from hal import hal_temp_humidity_sensor as temp_sensor

sensors = temp_sensor.get_available_sensors()

MIN_TEMP = 2.0
MAX_TEMP = 8.0

def read_temperatures():
    return [sensor.get_temperature() for sensor in sensors]

def all_within_range(temps):
    return all(MIN_TEMP <= t <= MAX_TEMP for t in temps)

def any_out_of_range(temps):
    return any(t < MIN_TEMP or t > MAX_TEMP for t in temps)

def enter_low_power_mode():
    print("Entering Low Power Mode")
    GPIO.output(LPM_PIN, GPIO.HIGH)
    GPIO.output(HPM_PIN, GPIO.LOW)

def enter_high_power_mode():
    print("Entering High Power Mode")
    GPIO.output(LPM_PIN, GPIO.LOW)
    GPIO.output(HPM_PIN, GPIO.HIGH)

try:
    while True:
        temperatures = read_temperatures()
        print(f"Temperatures: {temperatures}")
        
        if all_within_range(temperatures):
            enter_low_power_mode()
        elif any_out_of_range(temperatures):
            enter_high_power_mode()
        
        time.sleep(10)  # Check every 10 seconds

except KeyboardInterrupt:
    print("Shutting down gracefully")

finally:
    GPIO.cleanup()