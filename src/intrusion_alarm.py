from hal import hal_usonic as usonic
from hal import hal_buzzer as buzzer
import time
from picamera2 import Picamera2, Preview
import os

disable_capture_flag = False   # keep same name

# optional: tweak how often it can shoot
COOLDOWN_SEC = 5

def alarm():
    global disable_capture_flag

    # init as before
    usonic.init()
    buzzer.init()

    # read sensor FIRST; only touch camera if we actually detect intrusion
    sensor_val = usonic.get_distance()
    print(f"Distance: {sensor_val:.1f} cm")

    if sensor_val <= 20:
        # no intrusion
        return

    # simple cooldown using your existing flag/name
    if disable_capture_flag:
        return
    disable_capture_flag = True

    picam2 = None
    try:
        print("Intrusion detected! Alarm!")
        buzzer.beep(0.5, 0.5, 1)

        image_directory = "/home/pi/ET0735/Grp3/Kester2/static/images"
        os.makedirs(image_directory, exist_ok=True)

        timestamp = time.strftime("%Y%m%d-%H%M%S")
        image_path = f"{image_directory}/intrusion_{timestamp}.jpg"

        # camera only opened here; wrapped in try/finally
        picam2 = Picamera2()
        camera_config = picam2.create_still_configuration(main={"size": (1920,1080)})
        picam2.configure(camera_config)

        # preview can keep device busy on headless systems; comment out by default
        # picam2.start_preview(Preview.QTGL)

        picam2.start()
        time.sleep(0.2)  # tiny warm-up
        picam2.capture_file(image_path)
        print(f"Alert: Intrusion detected! Image saved as {image_path}")

    finally:
        # ALWAYS release camera so it can be used again
        try:
            if picam2 is not None:
                picam2.stop()
                picam2.close()
        except Exception:
            pass

        # small cooldown, then allow next capture
        time.sleep(COOLDOWN_SEC)
        disable_capture_flag = False
