"""
EMG Real-Time Visualiser
========================
Reads filtered EMG signal and envelope from Arduino over serial,
plots both in real time with labelled axes, threshold line,
and CSV data logging.

Requirements:
    pip install pyserial matplotlib numpy

Usage:
    1. Upload the Arduino firmware to your board
    2. Set the correct COM port below (check Device Manager)
    3. Run: python emg_visualiser.py
    4. Press Ctrl+C to stop and save the CSV
"""

import serial
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
import csv
import time
import sys

# -- Configuration -------------------------------------------------------------
PORT        = 'COM10'       # Change to your Arduino port
BAUD_RATE   = 115200
SAMPLE_RATE = 500          # Must match firmware SAMPLE_RATE
WINDOW_SEC  = 3            # Seconds of data to display
THRESHOLD   = 80           # Activation threshold (ADC units, 0-1023)
SAVE_CSV    = True         # Set False to disable data logging
CSV_FILE    = 'emg_data.csv'
VCC         = 5.0          # Supply voltage (V)
# ------------------------------------------------------------------------------

WINDOW_SAMPLES = WINDOW_SEC * SAMPLE_RATE

# Circular buffers
signal_buf   = deque([512] * WINDOW_SAMPLES, maxlen=WINDOW_SAMPLES)
envelope_buf = deque([0]   * WINDOW_SAMPLES, maxlen=WINDOW_SAMPLES)
time_buf     = deque([0.0] * WINDOW_SAMPLES, maxlen=WINDOW_SAMPLES)

# CSV setup
csv_file   = None
csv_writer = None
if SAVE_CSV:
    csv_file   = open(CSV_FILE, 'w', newline='')
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(['timestamp_s', 'signal_adc', 'envelope_adc',
                         'signal_mv', 'envelope_mv'])

# Serial connection
try:
    ser = serial.Serial(PORT, BAUD_RATE, timeout=1)
    print(f"Connected to {PORT} at {BAUD_RATE} baud.")
    time.sleep(2)  # Wait for Arduino to reset
except serial.SerialException as e:
    print(f"Error: Could not open {PORT}. Check the port and try again.\n{e}")
    sys.exit(1)

start_time = time.time()

# -- Figure layout -------------------------------------------------------------
fig, (ax_sig, ax_env, ax_fft) = plt.subplots(3, 1, figsize=(12, 8))
fig.suptitle('EMG Real-Time Visualiser', fontsize=14, fontweight='bold')
plt.subplots_adjust(hspace=0.5)

# Signal plot
ax_sig.set_title('Filtered EMG Signal')
ax_sig.set_xlabel('Time (s)')
ax_sig.set_ylabel('ADC Value (0-1023)')
ax_sig.set_ylim(0, 1023)
ax_sig.axhline(512, color='gray', linestyle='--', linewidth=0.8, label='VREF (2.5V)')
ax_sig.axhline(THRESHOLD, color='red', linestyle='--', linewidth=0.8,
               label=f'Threshold ({THRESHOLD})')
ax_sig.legend(loc='upper right', fontsize=8)
ax_sig.grid(True, alpha=0.3)
line_sig, = ax_sig.plot([], [], color='cyan', linewidth=0.8)

# Envelope plot
ax_env.set_title('EMG Envelope')
ax_env.set_xlabel('Time (s)')
ax_env.set_ylabel('ADC Value (0-1023)')
ax_env.set_ylim(0, 100)
ax_env.axhline(THRESHOLD, color='red', linestyle='--', linewidth=0.8,
               label=f'Threshold ({THRESHOLD})')
ax_env.legend(loc='upper right', fontsize=8)
ax_env.grid(True, alpha=0.3)
line_env, = ax_env.plot([], [], color='lime', linewidth=1.2)

# Activation indicator text
activation_text = ax_env.text(0.02, 0.85, '', transform=ax_env.transAxes,
                               fontsize=11, fontweight='bold', color='red')

# FFT plot
ax_fft.set_title('Frequency Spectrum (FFT)')
ax_fft.set_xlabel('Frequency (Hz)')
ax_fft.set_ylabel('Magnitude')
ax_fft.set_xlim(0, 250)
ax_fft.set_ylim(0, 100)
ax_fft.axvspan(72, 720, alpha=0.1, color='green', label='Passband (72-720 Hz)')
ax_fft.legend(loc='upper right', fontsize=8)
ax_fft.grid(True, alpha=0.3)
line_fft, = ax_fft.plot([], [], color='yellow', linewidth=0.8)

fig.patch.set_facecolor('#1e1e1e')
for ax in (ax_sig, ax_env, ax_fft):
    ax.set_facecolor('#2d2d2d')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.title.set_color('white')
    for spine in ax.spines.values():
        spine.set_edgecolor('gray')

# -- Animation update function -------------------------------------------------
def update(frame):
    lines_read = 0
    while ser.in_waiting > 0 and lines_read < 20:
        try:
            raw = ser.readline().decode('utf-8', errors='ignore').strip()
            if ',' in raw:
                parts = raw.split(',')
                if len(parts) == 2:
                    sig = int(parts[0])
                    env = int(parts[1])
                    t   = time.time() - start_time

                    signal_buf.append(sig)
                    envelope_buf.append(env)
                    time_buf.append(t)

                    if SAVE_CSV and csv_writer:
                        sig_mv = (sig / 1023.0) * VCC * 1000
                        env_mv = (env / 1023.0) * VCC * 1000
                        csv_writer.writerow([f'{t:.4f}', sig, env,
                                             f'{sig_mv:.2f}', f'{env_mv:.2f}'])
        except (ValueError, UnicodeDecodeError):
            pass
        lines_read += 1

    t_arr   = np.array(time_buf)
    sig_arr = np.array(signal_buf)
    env_arr = np.array(envelope_buf)

    # Update signal plot
    line_sig.set_data(t_arr, sig_arr)
    ax_sig.set_xlim(t_arr[0], t_arr[-1] + 0.01)

    # Update envelope plot
    line_env.set_data(t_arr, env_arr)
    ax_env.set_xlim(t_arr[0], t_arr[-1] + 0.01)

    # Activation indicator
    if env_arr[-1] > THRESHOLD:
        activation_text.set_text('MUSCLE ACTIVE')
    else:
        activation_text.set_text('')

    # FFT
    if len(sig_arr) >= SAMPLE_RATE:
        window    = np.hanning(len(sig_arr))
        fft_vals  = np.abs(np.fft.rfft((sig_arr - 512) * window))
        fft_freqs = np.fft.rfftfreq(len(sig_arr), d=1.0 / SAMPLE_RATE)
        fft_vals  = fft_vals / np.max(fft_vals + 1e-6) * 100
        mask      = fft_freqs <= 250
        line_fft.set_data(fft_freqs[mask], fft_vals[mask])

    return line_sig, line_env, line_fft, activation_text


# -- Run -----------------------------------------------------------------------
print("Starting visualiser. Press Ctrl+C or close the window to stop.")
try:
    ani = animation.FuncAnimation(fig, update, interval=50, blit=True,
                                  cache_frame_data=False)
    plt.show()
except KeyboardInterrupt:
    pass
finally:
    ser.close()
    if csv_file:
        csv_file.close()
        print(f"Data saved to {CSV_FILE}")
    print("Visualiser stopped.")
