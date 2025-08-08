from hal import hal_usonic as usonic
from hal import hal_buzzer as buzzer
import time
from picamera2 import Picamera2, Preview
import os

disable_capture_flag = False

def alarm():
    global disable_capture_flag

    usonic.init()
    buzzer.init()


    picam2 = Picamera2()
    camera_config = picam2.create_still_configuration(main={"size": (1920,1080)}, lores={"size": (640, 480)}, display="lores")
    picam2.configure(camera_config)
    picam2.start_preview(Preview.QTGL)
    picam2.start()
    time.sleep(2)

    image_directory = "/home/pi/ET0735/Grp3/Kester2/static/images"
    os.makedirs(image_directory, exist_ok=True)

    print("Monitoring for intrusion...")
    while True:
        sensor_val = usonic.get_distance()
        print(f"Distance: {sensor_val:.1f} cm")

        if sensor_val > 20:  
            print("Intrusion detected! Alarm!")
            buzzer.beep(0.5, 0.5, 1)
            image_directory = "/home/pi/ET0735/Grp3/Kester2/static/images/"
            os.makedirs(image_directory, exist_ok=True)

            timestamp = time.strftime("%Y%m%d-%H%M%S")
            image_path = f"{image_directory}/intrusion_{timestamp}.jpg"
            picam2.capture_file(image_path)

            
        
            print(f"Alert: Intrusion detected! Image saved as {image_path}")
            

            time.sleep(2)
    

        time.sleep(2)


        
