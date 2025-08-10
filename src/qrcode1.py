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

lcd.lcd_clear()
lcd.lcd_display_string("Waiting for", 1)  
lcd.lcd_display_string("QR Code...", 2)  

last_code = None  

try:
    while True:
        frame = picam2.capture_array()
        codes = decode(frame)  
        
        if codes:
            qr = codes[0]

            if qr.type != "QRCODE":
                lcd.lcd_clear()
                lcd.lcd_display_string("Not a QR Code", 1)
                lcd.lcd_display_string("Try Again", 2)
                time.sleep(2.0)
                continue

            code_data = qr.data.decode('utf-8')  

            if code_data == last_code:
                continue  

            lcd.lcd_clear()
            lcd.lcd_display_string("Payment Done", 1)
            lcd.lcd_display_string("Dispensing Drink...", 2)

            hal_dc_motor.set_motor_speed(100)
            time.sleep(2.0)

            lcd.lcd_clear()
            lcd.lcd_display_string("Drink Ready", 1)
            lcd.lcd_display_string("Thank You!", 2)

            last_code = code_data 
            time.sleep(2.0)

        else:
            last_code = None  

        time.sleep(0.1)  

except KeyboardInterrupt:
    picam2.close()
    print("QR scanner stopped.")