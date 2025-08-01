import time
import cv2  # OpenCV for image capture
from pyzbar.pyzbar import decode  # Pyzbar for QR code decoding
from picamera2 import Picamera2  # PiCamera2 module for camera access

import hal_dc_motor  # HAL module to control the DC motor
import hal_lcd  # HAL module to control the LCD display
import hal_rfid  # HAL module to control the RFID reader (REQ-06 placeholder)
import hal_payments  # Placeholder for payment module (REQ-13)

# Placeholder for generating QR code
def generate_qr_code(order_details):
    # TODO: Implement QR code generation with relevant order details
    pass

# Initialize the PiCamera2 and configure it for video capture
picam2 = Picamera2()
camera_config = picam2.create_preview_configuration(main={"format": "RGB888", "size": (640, 480)})
picam2.configure(camera_config)
picam2.start()  # Start the camera

# Initialize the LCD to a default message
hal_lcd.clear()
hal_lcd.set_line(0, "Waiting for")  # LCD message
hal_lcd.set_line(1, "QR Code...")  # LCD message

last_code = None  # To remember the last scanned code

try:
    while True:
        # Capture a frame from the camera as a NumPy array
        frame = picam2.capture_array()
        codes = decode(frame)  # Attempt to decode any QR codes in the frame
        
        if codes:
            qr = codes[0]
            code_data = qr.data.decode('utf-8')  # Decoded QR text

            if code_data == last_code:
                continue  # Skip immediate duplicate QR code

            if code_data in ["a1b2c3d4", "x9y8z7w6"]:  # Add valid QR codes here
                # Payment success handling (REQ-08)
                hal_lcd.clear()
                hal_lcd.set_line(0, "Payment Done")
                hal_lcd.set_line(1, "Dispensing Drink...")
                
                hal_dc_motor.dispense()  # Activate motor to dispense drink
                time.sleep(2.0)  # Allow time for drink dispensing
                
                hal_lcd.clear()
                hal_lcd.set_line(0, "Drink Ready")
                hal_lcd.set_line(1, "Thank You!")

            else:
                # Payment failed handling (REQ-09)
                hal_lcd.clear()
                hal_lcd.set_line(0, "Invalid QR code")
                hal_lcd.set_line(1, "Please Try Again")

            last_code = code_data  # Remember the QR code
            time.sleep(2.0)  # Delay to avoid rapid re-trigger

        else:
            last_code = None  # Reset last_code to process same code again

        time.sleep(0.1)  # Small delay to limit CPU usage

except KeyboardInterrupt:
    # Graceful exit on Ctrl+C
    picam2.close()
    print("QR scanner stopped.")
