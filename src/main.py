import time
import os
import threading
from flask import Flask, send_from_directory, render_template_string
from picamera2 import Picamera2
from hal import hal_keypad as kpad
from hal import hal_servo as servo
from hal import hal_buzzer as buzzer
from hal import hal_usonic as usonic

# ---------- CONFIG ----------
CAPTURE_DIR = "/home/pi/captured"
TRIGGER_MARGIN = 3.0   # cm beyond baseline to consider paper removed
CHECK_INTERVAL = 2.0   # seconds between ultrasonic sensor checks

# Ensure capture directory exists
os.makedirs(CAPTURE_DIR, exist_ok=True)

# Limit stored images to last 5 (remove older files if more than 5 exist)
existing_images = sorted(os.listdir(CAPTURE_DIR))
if len(existing_images) > 5:
    for old_file in existing_images[:-5]:
        try:
            os.remove(os.path.join(CAPTURE_DIR, old_file))
            print(f"[Images] Removed old image at startup: {old_file}")
        except Exception as e:
            print(f"[Images] Error removing file {old_file}: {e}")
    existing_images = existing_images[-5:]
# Initialize global images list (oldest-first order)
images_list = existing_images.copy()

# Global state variables
monitoring = True        # True = monitoring active; False = technician mode (paused)
paper_present = True     # True if paper/door currently detected (baseline state)
baseline_cm = 0.0        # Baseline distance when paper is attached (to be calibrated)

# ---------- INIT HARDWARE ----------
servo.init()
buzzer.init()
usonic.init()
servo.set_servo_position(0)    # Start with servo closed (0 degrees)
buzzer.turn_off()              # Ensure buzzer is off at start
# (Keypad will be initialized after defining the callback function)

# ---------- FLASK DASHBOARD ----------
app = Flask(__name__)
HTML_TEMPLATE = """
<!doctype html>
<html>
<head>
    <title>Intruder Dashboard</title>
    <meta http-equiv="refresh" content="5">  <!-- Refresh every 5 seconds -->
</head>
<body>
    <h1>Captured Intruder Images (Latest 5)</h1>
    {% if images %}
        {% for img in images %}
            <div>
                <img src="/images/{{ img }}" width="400" alt="Intruder image"><br>
                <p>{{ img }}</p>
            </div>
        {% endfor %}
    {% else %}
        <p><em>No intruder images captured yet.</em></p>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def index():
    # Display images (newest first) on the dashboard
    with camera_lock:
        recent_images = list(images_list)
    recent_images.reverse()  # show newest first
    return render_template_string(HTML_TEMPLATE, images=recent_images)

@app.route("/images/<filename>")
def serve_image(filename):
    # Serve image files from the capture directory
    return send_from_directory(CAPTURE_DIR, filename)

def run_dashboard():
    # Run the Flask app (dashboard) on 0.0.0.0:5000
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)

# ---------- FUNCTIONS ----------
camera_lock = threading.Lock()  # lock for camera access and image list updates

def capture_intruder():
    """Capture a photo of the intruder and manage stored images (keep last 5)."""
    global images_list
    filename = f"intruder_{int(time.time())}.jpg"
    filepath = os.path.join(CAPTURE_DIR, filename)
    try:
        # Use PiCamera2 to capture an image (thread-safe access)
        with camera_lock:
            picam2 = Picamera2()
            picam2.start()
            time.sleep(1)  # allow camera to warm up
            picam2.capture_file(filepath)
            picam2.stop()
            picam2.close()
        print(f"[Camera] Intruder image captured: {filename}")
    except Exception as e:
        # On error, ensure the camera is closed and log the error
        try:
            picam2.close()
        except:
            pass
        print(f"[Camera] Error capturing image: {e}")
    finally:
        # If a new image was saved, update the images list and remove the oldest if necessary
        if os.path.exists(filepath):
            with camera_lock:
                if len(images_list) >= 5:
                    oldest_name = images_list.pop(0)
                    try:
                        os.remove(os.path.join(CAPTURE_DIR, oldest_name))
                        print(f"[Images] Removed oldest image: {oldest_name}")
                    except Exception as err:
                        print(f"[Images] Error removing file {oldest_name}: {err}")
                images_list.append(filename)

def calibrate_baseline(samples=15):
    """Calibrate and return baseline distance (cm) with paper present by averaging multiple readings."""
    readings = []
    print("Calibrating baseline distance...")
    for i in range(samples):
        try:
            dist = usonic.get_distance()
        except Exception as e:
            print(f"Ultrasonic read error during calibration: {e}")
            continue
        # Only accept valid distances in a reasonable range
        if 1 <= dist <= 500:   # filter out zero or extremely large readings
            readings.append(dist)
        time.sleep(0.1)  # small delay between readings
    if len(readings) == 0:
        baseline = 30.0  # default baseline if no valid reading (use a moderate distance)
        print("Warning: No valid ultrasonic readings, using default baseline 30.0 cm")
    else:
        baseline = min(readings)  # use the minimum valid distance as the baseline
    baseline = round(baseline, 2)
    print(f"Baseline distance set to {baseline:.2f} cm (from {len(readings)} readings)")
    return baseline

def move_servo(position):
    """Move servo to the given angle (0-180 degrees). Repeat command to ensure it reaches the target."""
    for _ in range(3):
        servo.set_servo_position(position)
        time.sleep(0.1)

def on_key_press(key):
    """
    Keypad callback for key presses.
    '*' toggles technician mode (pause/resume monitoring).
    """
    global monitoring, paper_present, baseline_cm
    if key == '*':
        if monitoring:
            # Activate Technician Mode: pause monitoring and silence alarm, unlock servo
            monitoring = False
            buzzer.turn_off()       # stop alarm if it was sounding
            move_servo(30)          # open servo (e.g., unlock door for access)
            print("[Tech Mode] Activated. Monitoring paused, alarm off.")
        else:
            # Deactivate Technician Mode: resume monitoring after re-attaching paper
            move_servo(0)           # close servo (lock door)
            baseline_cm = calibrate_baseline()  # recalibrate baseline now that paper is attached
            paper_present = True    # reset state; paper is present again
            monitoring = True
            print("[Tech Mode] Deactivated. Monitoring resumed.")

# ---------- MAIN LOOP ----------
if __name__ == "__main__":
    # Start the Flask dashboard in a background thread
    threading.Thread(target=run_dashboard, daemon=True).start()
    print("System armed. Monitoring started. Dashboard available at http://<Pi-IP>:5000")
    # Perform initial baseline calibration (paper/door should be intact at start)
    baseline_cm = calibrate_baseline()
    paper_present = True
    monitoring = True
    # Initialize keypad with the callback and start the keypad listener thread
    kpad.init(on_key_press)
    threading.Thread(target=kpad.get_key, daemon=True).start()
    try:
        while True:
            # If monitoring is paused (technician mode), skip sensor checks
            if not monitoring:
                time.sleep(0.5)
                continue
            # Read current distance from the ultrasonic sensor
            try:
                current_distance = usonic.get_distance()
            except Exception as e:
                print(f"Ultrasonic read error: {e}")
                time.sleep(0.1)
                continue
            print(f"Distance: {current_distance:.2f} cm (Baseline: {baseline_cm:.2f} cm)")
            # Determine if paper/door has been removed (distance beyond threshold or no reading)
            no_paper = (current_distance == 0) or (current_distance > baseline_cm + TRIGGER_MARGIN)
            if no_paper and paper_present:
                # **Double-check the reading to avoid false alarm**
                time.sleep(0.2)  # short delay before confirmation
                try:
                    confirm_distance = usonic.get_distance()
                except Exception as e:
                    confirm_distance = current_distance  # use initial reading if confirm fails
                    print(f"Ultrasonic read error during confirmation: {e}")
                confirm_no_paper = (confirm_distance == 0) or (confirm_distance > baseline_cm + TRIGGER_MARGIN)
                if confirm_no_paper:
                    # Confirmed paper removal – trigger alarm and capture image
                    paper_present = False
                    print(f"[ALERT] Paper removal detected! Distance={current_distance:.2f} cm (Threshold={baseline_cm + TRIGGER_MARGIN:.2f} cm)")
                    buzzer.turn_on()  # sound the buzzer continuously until paper returns or system paused
                    threading.Thread(target=capture_intruder, daemon=True).start()  # capture intruder image in background
                else:
                    # False alarm – second reading indicates paper is still present
                    print(f"[DEBUG] False alarm: paper still detected on double-check (Distance2={confirm_distance:.2f} cm). No alert.")
                    # Adjust baseline if the baseline was off, using the confirmed distance
                    if 1 <= confirm_distance <= 500:
                        baseline_cm = round(confirm_distance, 2)
                        print(f"[DEBUG] Baseline adjusted to {baseline_cm:.2f} cm after false alarm.")
            elif not no_paper and not paper_present:
                # Paper reattached – stop alarm and recalibrate baseline
                paper_present = True
                print(f"[INFO] Paper re-detected at {current_distance:.2f} cm. Alarm off and recalibrating baseline.")
                buzzer.turn_off()  # stop the buzzer alarm
                baseline_cm = calibrate_baseline()  # update baseline now that paper is back
            # Wait before the next sensor check
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        # Graceful exit on Ctrl+C
        print("\nShutting down security system...")
    finally:
        # Ensure the buzzer is off and GPIO is cleaned up on exit
        buzzer.turn_off()
        try:
            import RPi.GPIO as GPIO
            GPIO.cleanup()
        except Exception:
            pass
        print("System exited. GPIO cleanup done.")
