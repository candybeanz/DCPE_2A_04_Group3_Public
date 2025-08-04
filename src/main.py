# Security version 1

import time
import threading
import os
from flask import Flask, send_from_directory, render_template_string
from picamera2 import Picamera2
from hal import hal_keypad as kpad
from hal import hal_servo as servo
from hal import hal_buzzer as buzzer
from hal import hal_usonic as usonic

# ---------- CONFIG ----------
CAPTURE_DIR = "/home/pi/captured"
TOGGLE_CODE_SEQUENCE = ['*', '2', '1']   # Code sequence to arm/disarm (was '1' before)
TRIGGER_MARGIN = 3                      # cm beyond baseline that indicates "no paper/door"
ALARM_DURATION = 10                     # seconds for buzzer to sound
CHECK_INTERVAL = 2                      # sensor polling interval in seconds
os.makedirs(CAPTURE_DIR, exist_ok=True)

# ---------- INIT HARDWARE ----------
kpad.init(lambda key: None)   # Initialize keypad (we'll poll manually for keys)
servo.init()
buzzer.init()
usonic.init()

# Ensure starting states
servo.set_servo_position(0)   # Lock closed at start
buzzer.turn_off()             # Buzzer off at start

# ---------- FLASK DASHBOARD ----------
app = Flask(__name__)
HTML_TEMPLATE = """... (HTML template for image dashboard) ..."""

@app.route("/")
def index():
    images = sorted(os.listdir(CAPTURE_DIR), reverse=True)
    return render_template_string(HTML_TEMPLATE, images=images)

@app.route("/images/<filename>")
def serve_image(filename):
    return send_from_directory(CAPTURE_DIR, filename)

def run_dashboard():
    app.run(host="0.0.0.0", port=5000)

# ---------- GLOBAL VARIABLES & SYNCHRONIZATION ----------
monitoring = False          # Armed state (False = disarmed)
baseline_cm = 0.0           # Baseline distance when paper is present
paper_present = True        # Whether paper/door is currently detected
code_buffer = []            # Stores recent key inputs for code sequence

camera_lock = threading.Lock()    # Lock for camera access
sensor_lock = threading.Lock()    # Lock for sensor (ultrasonic) access
armed_event = threading.Event()   # Event to signal sensor thread (acts like interrupt trigger)

# ---------- FUNCTIONS ----------
def capture_intruder():
    """Capture a photo of the intruder."""
    with camera_lock:
        try:
            picam2 = Picamera2()
            picam2.start()
            time.sleep(1)  # warm up camera
            filename = f"intruder_{int(time.time())}.jpg"
            filepath = os.path.join(CAPTURE_DIR, filename)
            picam2.capture_file(filepath)
            picam2.stop()
            picam2.close()
            print(f"Captured image: {filepath}")
        except Exception as e:
            try:
                picam2.close()
            except:
                pass
            print(f"Camera error: {e}")

def calibrate_baseline(samples=5):
    """Calibrate baseline distance with paper/door present."""
    global baseline_cm
    readings = []
    # Take several distance readings while paper is present
    with sensor_lock:  # ensure exclusive use of sensor
        for _ in range(samples):
            dist = usonic.get_distance()
            if 0 < dist < 1000:   # consider only valid readings
                readings.append(dist)
            time.sleep(0.2)
    baseline_cm = min(readings) if readings else 10.0  # default 10cm if no valid reading
    print(f"Calibrated baseline (paper present): {baseline_cm:.2f} cm")
    return baseline_cm

def move_servo(position):
    """Move servo to the given position (repeat to ensure it registers)."""
    for _ in range(3):
        servo.set_servo_position(position)
        time.sleep(0.1)

def handle_key_input(key):
    """Process a key press for arming/disarming code."""
    global monitoring, paper_present
    # Convert key to string and add to buffer
    code_buffer.append(str(key))
    if len(code_buffer) > len(TOGGLE_CODE_SEQUENCE):
        code_buffer.pop(0)  # keep buffer length at most 3

    # Check if the buffer matches the code sequence *21
    if code_buffer == TOGGLE_CODE_SEQUENCE:
        code_buffer.clear()  # reset after recognizing code
        monitoring = not monitoring  # toggle armed state

        if monitoring:  # System is being armed
            # Check if paper/door is currently in place
            with sensor_lock:
                current_dist = usonic.get_distance()
            if current_dist != 0 and current_dist <= baseline_cm + TRIGGER_MARGIN:
                calibrate_baseline()  # Paper present, update baseline
                print("Monitoring ENABLED. Servo closed and baseline recalibrated.")
            else:
                print("Monitoring ENABLED, but no paper/door detected on arming! Alarm will trigger if not resolved.")
                # (Keep old baseline to catch the missing paper condition)
            paper_present = True            # assume paper should be there upon arming
            move_servo(0)                   # close/lock the servo
            armed_event.set()               # signal sensor thread to start monitoring:contentReference[oaicite:7]{index=7}
        else:  # System is being disarmed
            print("Monitoring DISABLED (Technician Mode). Servo open and alarm silenced.")
            buzzer.turn_off()               # stop any ongoing alarm immediately
            move_servo(30)                  # open/unlock the servo
            armed_event.clear()             # pause sensor monitoring thread:contentReference[oaicite:8]{index=8}

def sensor_monitor():
    """Thread function to monitor the ultrasonic sensor and trigger alarms."""
    global paper_present, baseline_cm
    while True:
        # Wait until the system is armed to proceed (blocks when disarmed)
        armed_event.wait()  # returns when armed_event is set:contentReference[oaicite:9]{index=9}
        # Continuous monitoring loop (runs only when armed_event is set)
        while armed_event.is_set():
            # Measure distance with thread-safe access to sensor
            with sensor_lock:
                dist = usonic.get_distance()
            print(f"Distance: {dist:.2f} cm (Baseline: {baseline_cm:.2f} cm)")
            # Determine if paper/door is missing beyond the threshold
            no_paper = (dist == 0) or (dist > baseline_cm + TRIGGER_MARGIN)

            if no_paper and paper_present:
                # Paper was there and now is removed -> intruder detected
                print("PAPER/DOOR REMOVED! Triggering alarm and capturing image.")
                paper_present = False
                # Start buzzer alarm and camera capture in separate threads
                threading.Thread(target=buzzer.turn_on_with_timer, args=(ALARM_DURATION,), daemon=True).start()
                threading.Thread(target=capture_intruder, daemon=True).start()

            elif not no_paper and not paper_present:
                # Paper has been reinserted after being removed
                paper_present = True
                print("Paper/door re-detected. Resetting alarm state and recalibrating baseline.")
                calibrate_baseline()  # recalibrate baseline now that paper is back

            # Wait for a short interval before next check, but break early if disarmed
            for _ in range(int(CHECK_INTERVAL * 10)):  # loop in 0.1s increments
                if not armed_event.is_set():
                    break  # break out early if system disarmed during wait
                time.sleep(0.1)
        # Loop repeats: if disarmed, `armed_event.wait()` will block until armed again

# ---------- STARTUP ----------
if __name__ == "__main__":
    # Start the web dashboard in a daemon thread
    threading.Thread(target=run_dashboard, daemon=True).start()

    # Initial setup: calibrate baseline and arm system by default
    baseline_cm = calibrate_baseline()  # establish baseline with paper present
    monitoring = True
    paper_present = True
    armed_event.set()  # mark system as armed to start sensor monitoring
    print("System armed. Monitoring started. Dashboard available at http://<Pi-IP>:5000")

    # Start the sensor monitoring thread (daemon)
    threading.Thread(target=sensor_monitor, daemon=True).start()

    # Main loop: Poll keypad and handle input
    try:
        while True:
            # Scan keypad matrix for a key press (non-blocking)
            pressed_key = None
            for i in range(3):  # for each column
                kpad.GPIO.output(kpad.COL[i], 0)
                for j in range(4):  # for each row
                    if kpad.GPIO.input(kpad.ROW[j]) == 0:  # a key is pressed
                        pressed_key = kpad.MATRIX[j][i]
                        # Debounce: wait until key is released
                        while kpad.GPIO.input(kpad.ROW[j]) == 0:
                            time.sleep(0.05)
                        kpad.GPIO.output(kpad.COL[i], 1)
                        break  # break out of row loop
                else:
                    kpad.GPIO.output(kpad.COL[i], 1)
                    continue
                break  # break out of column loop if key found

            # If a key was pressed, process it
            if pressed_key is not None:
                handle_key_input(pressed_key)

            time.sleep(0.1)  # small delay to prevent high CPU usage
    except KeyboardInterrupt:
        print("System stopped.")
