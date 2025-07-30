# Simulated hardware states and data
valid_code = "1234"
intrusion_detected = False
temperature = 7.0  # Celsius
humidity = 55      # Percentage
temperature_threshold = 10.0
humidity_threshold = 60

# Requirement REQ-17
def login_to_webpage():
    print("Technician logging into Vending Machine Web Interface...\n")
    return True

# REQ-18
def monitor_temperature_sensor():
    print(f"Temperature Sensor Reading: {temperature}°C")
    return temperature

# REQ-19
def control_stock_count():
    stock_count = 20
    print(f"Stock Count: {stock_count} items")
    return stock_count

# REQ-20, 21, 22
def detect_intrusion(ultrasonic_triggered, special_code_entered):
    if ultrasonic_triggered and not special_code_entered:
        global intrusion_detected
        intrusion_detected = True
        trigger_buzzer()
        capture_and_send_image()
    elif ultrasonic_triggered and special_code_entered:
        print("Valid user code detected. No alarm triggered (REQ-23).\n")

# REQ-21
def trigger_buzzer():
    print("Intrusion detected! Buzzer (GPIO18) ACTIVATED!\n")

# REQ-22
def capture_and_send_image():
    print("Capturing image using vending machine's camera...")
    print("Sending image to technician for review...\n")

# REQ-23
def validate_code(code):
    return code == valid_code

def interrupt_handler():
    print("\n[Interrupt Detected]")
    code = input("Enter special code: ")
    is_valid = validate_code(code)
    detect_intrusion(ultrasonic_triggered=True, special_code_entered=is_valid)

    # REQ-24 & REQ-25
def monitor_environment():
    print(f"Humidity Sensor Reading: {humidity}%")
    if temperature > temperature_threshold or humidity > humidity_threshold:
        notify_technician()
    return humidity

def notify_technician():
    print("ALERT: Temperature or humidity exceeds safe threshold!\n")

def display_info(temperature, stock_count):
    print("\n--- Vending Machine Display ---")
    print(f"Line 1: Temperature = {temperature}°C")
    print(f"Line 2: Stock Count = {stock_count} items")
    print("--------------------------------\n")

def main():
    print("=== VENDING MACHINE SYSTEM START ===\n")

    if login_to_webpage():
        temp = monitor_temperature_sensor()
        stock = control_stock_count()
        hum = monitor_environment()
        display_info(temp, stock)

        interrupt = input("Interrupt (yes/no)? ").strip().lower()
        if interrupt == "yes":
            interrupt_handler()

    print("\n=== SYSTEM END ===")

if __name__ == "__main__":
    main()