
from fastapi.responses import FileResponse
from pathlib import Path

import serial
import threading
import time

from collections import deque
from statistics import mean

from fastapi import FastAPI


app = FastAPI(title="HydroFloat API")


# --------------------------------------------------
# Arduino configuration
# --------------------------------------------------

SERIAL_PORT = "COM5"
BAUD_RATE = 115200


# --------------------------------------------------
# Store recent readings
# --------------------------------------------------

readings = deque(maxlen=5)

latest_ppm = 0.0
average_ppm = 0.0

latest_density = 1000.0
average_density = 1000.0

connected = False
error_message = "Waiting for Arduino"

lock = threading.Lock()


# --------------------------------------------------
# PPM to Density Conversion
# --------------------------------------------------

def ppm_to_density(ppm):

    # Approximation for dilute water-based solutions
    density = 1000 + (ppm / 1000)

    return density


# --------------------------------------------------
# Arduino Serial Reading
# --------------------------------------------------

def read_arduino():

    global latest_ppm
    global average_ppm
    global latest_density
    global average_density
    global connected
    global error_message

    while True:

        try:

            print("Connecting to Arduino...")

            with serial.Serial(
                SERIAL_PORT,
                BAUD_RATE,
                timeout=2
            ) as arduino:

                time.sleep(2)

                with lock:
                    connected = True
                    error_message = ""

                print("Arduino connected!")

                while True:

                    line = arduino.readline().decode(
                        "utf-8",
                        errors="ignore"
                    ).strip()

                    if not line:
                        continue

                    try:

                        ppm = float(line)

                        # Convert PPM to density
                        density = ppm_to_density(ppm)

                        with lock:

                            latest_ppm = ppm
                            latest_density = density

                            readings.append(ppm)

                            average_ppm = mean(readings)

                            average_density = ppm_to_density(
                                average_ppm
                            )

                        print(
                            f"PPM: {ppm:.1f} | "
                            f"Density: {density:.3f} kg/m3 | "
                            f"Average PPM: {average_ppm:.1f} | "
                            f"Average Density: {average_density:.3f} kg/m3"
                        )

                    except ValueError:
                        continue

        except Exception as e:

            with lock:
                connected = False
                error_message = str(e)

            print("Arduino connection error:", e)

            time.sleep(2)


# --------------------------------------------------
# Startup
# --------------------------------------------------

@app.on_event("startup")
def startup():

    thread = threading.Thread(
        target=read_arduino,
        daemon=True
    )

    thread.start()


# --------------------------------------------------
# Home API
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to HydroFloat API",
        "status": "Running"
    }


# --------------------------------------------------
# Latest Sensor Data API
# --------------------------------------------------

@app.get("/api/latest")
def get_latest():

    with lock:

        return {
            "connected": connected,

            "ppm": round(latest_ppm, 1),

            "average_ppm": round(average_ppm, 2),

            "density": round(latest_density, 3),

            "average_density": round(average_density, 3),

            "density_unit": "kg/m3",

            "error": error_message
        }


# --------------------------------------------------
# Dashboard
# --------------------------------------------------

@app.get("/dashboard")
def dashboard():

    file_path = (
        Path(__file__).parent
        / "frontend"
        / "index.html"
    )

    return FileResponse(file_path)
