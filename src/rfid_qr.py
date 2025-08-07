import time
from hal import hal_lcd as LCD
from hal import hal_rfid_reader as rfid_reader
from hal import hal_dc_motor as dc_motor
from hal import hal_keypad as keypad
from threading import Thread
import queue
from picamera2 import Picamera2, Preview

shared_keypad_queue = queue.Queue()

def key_pressed(key):
    shared_keypad_queue.put(key)

# REQ-05: Main menu display
def show_main_menu(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("1. RFID", 1)
    lcd.lcd_display_string("2. QR/Barcode", 2)

# REQ-08, REQ-10, REQ-11: Successful payment handling
def handle_payment_success(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("Payment Done.", 1)
    lcd.lcd_display_string("Dispensing Drink...", 2)
    time.sleep(2)

    # REQ-10: Activate DC motor
    dc_motor.set_motor_speed(50)
    time.sleep(3)
    dc_motor.set_motor_speed(0)

    # REQ-11: Completion message
    lcd.lcd_clear()
    lcd.lcd_display_string("Drink Ready.", 1)
    lcd.lcd_display_string("Thank You!", 2)
    time.sleep(3)

# REQ-09: Failed payment handling
def handle_payment_failure(lcd, message="Payment Failed."):
    lcd.lcd_clear()
    lcd.lcd_display_string(message, 1)
    lcd.lcd_display_string("Please Try Again.", 2)
    time.sleep(3)

# REQ-07, REQ-14: QR code capture function
def capture_qr_code(lcd):
    lcd.lcd_clear()
    lcd.lcd_display_string("Preparing Camera", 1)
    lcd.lcd_display_string("Please Wait...", 2)
    
    try:
        picam2 = Picamera2()
        camera_config = picam2.create_still_configuration(
            main={"size": (1920, 1080)},
            lores={"size": (640, 480)},
            display="lores"
        )
        picam2.configure(camera_config)
        
        picam2.start_preview(Preview.QTGL)
        picam2.start()
        time.sleep(2)  

        picam2.capture_file("test.jpg")
        
        picam2.stop_preview()
        picam2.stop()
        
        lcd.lcd_clear()
        lcd.lcd_display_string("QR Code Captured", 1)
        time.sleep(1)
        
        return "test.jpg"
        
    except Exception as e:
        handle_payment_failure(lcd, "Camera Error")
        print(f"Camera error: {str(e)}")
        return None

# REQ-06: RFID payment handler
def handle_rfid_payment(lcd, reader):
    lcd.lcd_clear()
    lcd.lcd_display_string("Scan RFID Card", 1)

    rfid_id = reader.read_id_no_block()
    time.sleep(1)

    if rfid_id != "None":
        handle_payment_success(lcd)
    else:
        handle_payment_failure(lcd)

# REQ-07, REQ-12, REQ-13, REQ-14: QR payment handler
def handle_qr_payment(lcd):
    qr_image = capture_qr_code(lcd)
    if qr_image:
        # TBD
        handle_payment_success(lcd)

def main():
    lcd = LCD.lcd()
    lcd.lcd_clear()

    reader = rfid_reader.init()
    dc_motor.init()
    keypad.init(key_pressed)

    keypad_thread = Thread(target=keypad.get_key)
    keypad_thread.start()

    while True:
        # REQ-05: Main menu
        show_main_menu(lcd)

        key = shared_keypad_queue.get()

        if key == 1:
            # REQ-06: RFID payment
            handle_rfid_payment(lcd, reader)
        elif key == 2:
            # REQ-07: QR payment
            handle_qr_payment(lcd)
        else:
            lcd.lcd_clear()
            lcd.lcd_display_string("Invalid Option", 1)
            time.sleep(2)

if __name__ == '__main__':
    main()
