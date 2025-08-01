import time
import RPi.GPIO as GPIO
from hal import hal_temp_humidity_sensor as temp_sensor
from hal import hal_buzzer as buzzer
from hal import hal_usonic as ultrasonic


VALID_CODE = "1234"
TEMP_THRESHOLD = 30.0  # Degrees Celsius

# Initialize DHT11 Sensor
temp_sensor.init()

def login_to_webpage():
    print("Technician logged in.")

def monitor_temperature():
    temperature = temp_sensor.read_temp()
    if temperature != -100:
        print(f"Temp: {temperature:.1f}°C")
        if temperature > TEMP_THRESHOLD:
            notify_technician()
    else:
        print("Failed to read from DHT sensor.")
    return temperature

def notify_technician():
    print("ALERT: Temperature out of range! Technician notified.")

def monitor_stock():
    stock = 20  # Simulated value
    print(f"Stock Count: {stock}")
    return stock

def display_info(temp, stock):
    print("\n--- DISPLAY ---")
    print(f"Line 1: Temperature = {temp:.1f}°C")
    print(f"Line 2: Stock Count = {stock}")
    print("---------------\n")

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

def trigger_buzzer():
    GPIO.output(buzzer, True)
    time.sleep(2)
    GPIO.output(buzzer, False)

def detect_intrusion(special_code_entered):
    distance = read_distance()
    print(f"Ultrasonic distance: {distance:.1f} cm")
    if distance < 10:  # Door opened
        if not special_code_entered:
            print("Intrusion detected! Sounding buzzer and alerting technician.")
            trigger_buzzer()
            capture_image()
        else:
            print("Valid code detected. No alarm triggered (Servicing mode).")

def capture_image():
    print("Capturing image from camera... [Simulated]")
    print("Sending image to technician... [Simulated]")

def validate_code(code):
    return code == VALID_CODE

def interrupt_handler():
    print("[INTERRUPT] Technician override initiated.")
    code = input("Enter technician code: ")
    is_valid = validate_code(code)
    detect_intrusion(is_valid)

def main():
    try:
        print("=== VENDING MACHINE SYSTEM START ===\n")
        login_to_webpage()
        temp = monitor_temperature()
        stock = monitor_stock()
        display_info(temp, stock)

        interrupt = input("Interrupt? (yes/no): ").strip().lower()
        if interrupt == "yes":
            interrupt_handler()

        print("\n=== SYSTEM END ===")

    except KeyboardInterrupt:
        print("Program interrupted by user.")
    finally:
        GPIO.cleanup()

if __name__ == "__main__":
    main()