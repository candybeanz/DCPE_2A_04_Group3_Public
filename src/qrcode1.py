import time
from pyzbar.pyzbar import decode  
from picamera2 import Picamera2  
from hal import hal_dc_motor  
from hal import hal_lcd as LCD

picam2 = Picamera2()
camera_config = picam2.create_preview_configuration(main={"format": "RGB888", "size": (640, 480)})
picam2.configure(camera_config)
picam2.start()  

lcd = LCD.lcd()
hal_dc_motor.init()

def show_waiting_message():
    lcd.lcd_clear()
    lcd.lcd_display_string("Waiting for", 1)  
    lcd.lcd_display_string("QR Code...", 2)

show_waiting_message()
last_code = None  

try:
    while True:
        timeout_duration = 60  
        start_time = time.time()

        while time.time() - start_time < timeout_duration:
            frame = picam2.capture_array()
            codes = decode(frame)  

            if codes:
                qr = next((c for c in codes if c.type == "QRCODE"), None)

                if qr is None:
                    lcd.lcd_clear()
                    lcd.lcd_display_string("Not a QR Code", 1)
                    lcd.lcd_display_string("Try Again", 2)
                    time.sleep(2.0)
                    show_waiting_message()
                    continue

                code_data = qr.data.decode('utf-8')  

                if code_data == last_code:
                    continue  

                lcd.lcd_clear()
                lcd.lcd_display_string("Payment Done!", 1)
                lcd.lcd_display_string("Dispensing Drink...", 2)

                hal_dc_motor.set_motor_speed(100)
                time.sleep(5.0)
                hal_dc_motor.set_motor_speed(0)

                lcd.lcd_clear()
                lcd.lcd_display_string("Drink Ready!", 1)
                lcd.lcd_display_string("Thank You!", 2)

                last_code = code_data 
                time.sleep(2.0)

                show_waiting_message()
                break 

            time.sleep(0.1)  

        else:
            lcd.lcd_clear()
            lcd.lcd_display_string("Payment Timeout.", 1)
            lcd.lcd_display_string("Please Try Again.", 2)
            time.sleep(3.0)
            show_waiting_message()

except KeyboardInterrupt:
    hal_dc_motor.set_motor_speed(0)
    picam2.close()
    print("QR scanner stopped.")