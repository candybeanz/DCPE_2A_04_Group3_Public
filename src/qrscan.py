from PIL import Image
from pyzbar.pyzbar import decode
import time
from picamera2 import Picamera2, Preview
from hal import hal_lcd as LCD


lcd = LCD.lcd()

# QR code data matching the drinks
qr_code_map = {
    "Coke_Paid": "Coke",
    "GreenTea_Paid": "Green Tea",
    "Sprite_Paid": "Sprite",
    "Water_Paid": "Water"
}

# Updated capture_qr_code function to wait until a QR code is detected
def capture_qr_code():

    lcd.lcd_clear()
    lcd.lcd_display_string("Preparing Camera", 1)
    lcd.lcd_display_string("Please Wait...", 2)
    
    try:
        picam2 = Picamera2()
        camera_config = picam2.create_still_configuration(
            main={"size": (1920, 1080)},  # Set high resolution for better QR scanning
            lores={"size": (640, 480)},  # Low-res preview
            display="lores"
        )
        picam2.configure(camera_config)
        
        picam2.start_preview(Preview.QTGL)
        picam2.start()
        time.sleep(2)  # Wait for the camera to adjust focus and lighting

        while True:

     
            picam2.capture_file("captured_qr.jpg")  # Capture a single frame
            
            # Open the captured image using PIL
            img = Image.open("captured_qr.jpg")
            
            # Decode the QR code using pyzbar
            qr_codes = decode(img)

            if qr_codes:  # If QR codes are detected
                for qr_code in qr_codes:
                    qr_data = qr_code.data.decode('utf-8').strip()  # Decode QR data and clean it by stripping extra spaces
                    print(f"Decoded QR Data: '{qr_data}'")  # Debug: Print the QR data

                    # Display QR code data on LCD
                    lcd.lcd_clear()
                    lcd.lcd_display_string("QR Code:", 1)
                    lcd.lcd_display_string(qr_data, 2)
                    time.sleep(3) 

                    picam2.stop()     
                    picam2.close()
                    return qr_data  
                    
       
            time.sleep(1)
            
    except Exception as e:
        print(f"Camera error: {str(e)}")
        lcd.lcd_clear()
        lcd.lcd_display_string("Camera Error", 1)
        time.sleep(2)
        return None

def main():
    capture_qr_code()  # Run the QR code capture function

if __name__ == '__main__':
    main()
