import time
import cv2 
from pyzbar.pyzbar import decode  
from picamera2 import Picamera2  

import hal_dc_motor  
import hal_lcd  
import hal_rfid  # HAL module to control the RFID reader (REQ-06 placeholder)
import hal_payments  # Placeholder for payment module (REQ-13)

# Placeholder for generating QR code
def generate_qr_code(order_details):
    # TODO: Implement QR code generation with relevant order details
    pass

picam2 = Picamera2()
camera_config = picam2.create_preview_configuration(main={"format": "RGB888", "size": (640, 480)})
picam2.configure(camera_config)
picam2.start()  

hal_lcd.clear()
hal_lcd.set_line(0, "Waiting for")  
hal_lcd.set_line(1, "QR Code...")  

last_code = None  

try:
    while True:
        frame = picam2.capture_array()
        codes = decode(frame)  
        
        if codes:
            qr = codes[0]
            code_data = qr.data.decode('utf-8')  

            if code_data == last_code:
                continue  

            if code_data in ["a1b2c3d4", "x9y8z7w6"]:  
                # Payment success handling (REQ-08)
                hal_lcd.clear()
                hal_lcd.set_line(0, "Payment Done")
                hal_lcd.set_line(1, "Dispensing Drink...")
                
                hal_dc_motor.dispense()  # Activate motor to dispense drink
                time.sleep(2.0) 
                
                hal_lcd.clear()
                hal_lcd.set_line(0, "Drink Ready")
                hal_lcd.set_line(1, "Thank You!")

            else:
                # Payment failed handling (REQ-09)
                hal_lcd.clear()
                hal_lcd.set_line(0, "Invalid QR code")
                hal_lcd.set_line(1, "Please Try Again")

            last_code = code_data 
            time.sleep(2.0) 

        else:
            last_code = None  

        time.sleep(0.1)  

except KeyboardInterrupt:
    picam2.close()
    print("QR scanner stopped.")
