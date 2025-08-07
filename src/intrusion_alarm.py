from hal import hal_usonic as usonic
from hal import hal_buzzer as buzzer
import time
from picamera2 import Picamera2, Preview
import os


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

def get_last_five_images():
    images = [f for f in os.listdir(image_directory) if f.endswith('.jpg')]
    images.sort(key=lambda x: os.path.getmtime(os.path.join(image_directory, x)), reverse=True)
    return images[:5]




try:
    print("Monitoring for intrusion...")
    while True:
        sensor_val = usonic.get_distance()
        print(f"Distance: {sensor_val:.1f} cm")

        if sensor_val > 20:  
            print("Intrusion detected! Alarm!")
            buzzer.beep(0.5, 0.5, 1)

            timestamp = time.strftime("%Y%m%d-%H%M%S")
            image_path = f"{image_directory}/intrusion_{timestamp}.jpg"
            picam2.capture_file(image_path)

            
            last_five_images = get_last_five_images()
            print(f"Alert: Intrusion detected! Image saved as {image_path}")
            

            time.sleep(2)
        else:
            pass

        time.sleep(2)

except KeyboardInterrupt:
    print("\nExiting and cleaning up...")
    
