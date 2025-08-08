import time
import RPi.GPIO as GPIO
from hal import hal_temp_humidity_sensor as temp_sensor

TEMP_THRESHOLD = 20.0  # Degrees Celsius

# Initialize DHT11 Sensor
temp_sensor.init()

def login_to_webpage():
    print("Technician logged in.")

def monitor_temperature():
    temperature, _ = temp_sensor.read_temp()
    if temperature != -100:
        print(f"Temp: {temperature:.1f}°C")
        if temperature > TEMP_THRESHOLD:
            notify_technician()
    else:
        print("Failed to read from DHT sensor.")
    return temperature

def notify_technician():
    print("ALERT: Temperature out of range! Technician notified.")

def display_info(temperature):
    print("\n--- DISPLAY ---")
    print(f"Line 1: Temperature = {temperature:.1f}°C")
    print("---------------\n")


def main():
    try:
        print("=== VENDING MACHINE SYSTEM START ===\n")
        login_to_webpage()
        temperature = monitor_temperature()
        display_info(temperature)

    except KeyboardInterrupt:
        print("Program interrupted by user.")
    finally:
        GPIO.cleanup()

if __name__ == "__main__":
    main()