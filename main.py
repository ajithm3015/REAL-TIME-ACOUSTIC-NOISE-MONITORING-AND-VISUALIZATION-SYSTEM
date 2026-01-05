import sounddevice as sd       # For recording audio from the microphone
import numpy as np             # For mathematical calculations (RMS, dB, random values)
import matplotlib.pyplot as plt # For real-time plotting of graphs
from collections import deque  # For storing recent data efficiently
import sys                     # For reading terminal input
import select                  # For detecting key presses in terminal

# === Real-time Setup ===
duration = 0.3   # Length of each audio sample in seconds
fs = 44100       # Audio sampling frequency (44,100 samples per second)
max_points = 100 # Maximum data points to keep for plotting

# Deques to store real-time values (before and after noise reduction)
noise_before, success_before, energy_before = deque(maxlen=max_points), deque(maxlen=max_points), deque(maxlen=max_points)
noise_after, success_after, energy_after = deque(maxlen=max_points), deque(maxlen=max_points), deque(maxlen=max_points)

# Threshold for transmission success (if noise < threshold → success = 1)
success_threshold = 75

# Function to record sound and convert to dB
def get_rms_db():
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float64') # Record audio
    sd.wait()  # Wait until recording is done
    rms = np.sqrt(np.mean(recording**2)) # Calculate RMS value of audio
    db = 20 * np.log10(rms + 1e-6) + 94  # Convert RMS to decibels (dB) with rough calibration
    return db

# Start in 'before' mode
mode = "before"
print("📢 Real-time Noise Monitoring Started")
print("🔴 Press Enter in terminal OR press any key in plot window to switch to 'After Noise Reduction' mode...")

# Set up interactive plotting
plt.ion()
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8)) # Two plots in one window

while True:
    try:
        # Check for Enter key in terminal to switch mode
        if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
            input()  # Clear the Enter key press
            if mode != "after":
                mode = "after"
                print("🟢 Switched to 'After Noise Reduction' Mode!")

        # Check for key press in matplotlib window
        if plt.waitforbuttonpress(0.01):
            if mode != "after":
                mode = "after"
                print("🟢 Switched to 'After Noise Reduction' Mode!")

        # Get noise level in dB from microphone
        db = get_rms_db()

        # Calculate success rate and energy efficiency
        success = 1 if db < success_threshold else 0
        energy = 100 - (db - 60 + np.random.rand() * 3) # Random small variation for realism

        # Store data in before/after lists depending on mode
        if mode == "before":
            noise_before.append(db)
            success_before.append(success)
            energy_before.append(energy)
        else:
            noise_after.append(db)
            success_after.append(success)
            energy_after.append(energy)

        # Clear previous graphs
        ax1.clear()
        ax2.clear()

        # === First graph: Noise vs Transmission Success ===
        ax1.plot(noise_before, success_before, color='red', label='Before Noise Reduction')
        ax1.plot(noise_after, success_after, color='green', label='After Noise Reduction')
        ax1.set_title("Noise vs Transmission Success (Real-Time)")
        ax1.set_xlabel("Sample #")         # X-axis: number of samples
        ax1.set_ylabel("Transmission (1=Success)") # Y-axis: 1 = success, 0 = fail
        ax1.legend()
        ax1.grid(True)

        # === Second graph: Noise vs Energy Efficiency ===
        ax2.plot(noise_before, energy_before, color='red', label='Before Noise Reduction')
        ax2.plot(noise_after, energy_after, color='green', label='After Noise Reduction')
        ax2.set_title("Noise vs Energy Efficiency (Real-Time)")
        ax2.set_xlabel("Sample #")         # X-axis: number of samples
        ax2.set_ylabel("Energy Level (%)") # Y-axis: energy efficiency
        ax2.legend()
        ax2.grid(True)

        # Adjust layout and refresh plot
        plt.tight_layout()
        plt.pause(0.01)

    except KeyboardInterrupt:  # Stop when Ctrl + C is pressed
        print("🛑 Real-time monitoring stopped by user.")
        break
