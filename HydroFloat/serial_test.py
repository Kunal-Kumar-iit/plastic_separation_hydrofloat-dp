
import serial
import time

# Arduino connection settings
PORT = "COM5"
BAUD_RATE = 115200

try:
    arduino = serial.Serial(
        PORT,
        BAUD_RATE,
        timeout=2
    )

    time.sleep(2)

    print("Arduino connected successfully!")
    print("Receiving TDS readings...\n")

    while True:

        line = arduino.readline().decode(
            "utf-8",
            errors="ignore"
        ).strip()

        if line:

            try:
                ppm = float(line)

                print(f"TDS Value: {ppm:.1f} ppm")

            except ValueError:
                print("Invalid data:", line)

except serial.SerialException as e:
    print("Serial connection error:", e)

except KeyboardInterrupt:
    print("\nProgram stopped.")

finally:
    if 'arduino' in locals() and arduino.is_open:
        arduino.close()
        print("Arduino disconnected.")
