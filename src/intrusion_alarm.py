import RPi.GPIO as GPIO
import time
import shutil
import os

# Pins
TRIG = 25
ECHO = 27
BUZZER = 18

GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.setup(BUZZER, GPIO.OUT)

PLACEHOLDER_IMAGE = "/home/pi/sample_intruder.jpg"
CAPTURED_IMAGE = "/home/pi/intrusion.jpg"

def measure_distance():
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    start = time.time()
    stop = time.time()

    while GPIO.input(ECHO) == 0:
        start = time.time()
    while GPIO.input(ECHO) == 1:
        stop = time.time()

    elapsed = stop - start
    distance = (elapsed * 34300) / 2
    return distance

try:
    print("Monitoring for intrusion...")
    while True:
        dist = measure_distance()
        print(f"Distance: {dist:.1f} cm")

        if dist > 15:  # Paper removed (door opened)
            print("Intrusion detected! Alarm!")
            GPIO.output(BUZZER, True)

            # Simulate taking a photo
            shutil.copy(PLACEHOLDER_IMAGE, CAPTURED_IMAGE)
            print(f"Alert: Intrusion detected! Image saved as {CAPTURED_IMAGE}")
            
            # Show image on screen
            os.system(f"feh {CAPTURED_IMAGE} &")

            time.sleep(0.5)
            GPIO.output(BUZZER, False)
        else:
            GPIO.output(BUZZER, False)

        time.sleep(0.5)

except KeyboardInterrupt:
    print("\nExiting and cleaning up...")
    GPIO.output(BUZZER, False)
    GPIO.cleanup()
