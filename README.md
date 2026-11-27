# Compact Surface EMG Signal Acquisition System

> A low-cost, open-source surface EMG sensor built on a custom single-layer PCB — from schematic to 3D-printed enclosure.

---

## Overview

This project designs, fabricates, and validates a complete surface electromyography (sEMG) acquisition system using the LM324N quad op-amp on a custom single-layer PCB. The system captures muscle electrical activity non-invasively, processes it digitally on an Arduino Nano, and visualises it in real time on a PC using a Python application.

Total BOM cost: **under Rs. 250 per unit.**

---

## Features

- **Custom single-layer PCB** — fabricatable by toner-transfer or UV photoresist etching, no professional manufacturing required
- **3-op-amp instrumentation amplifier** — ×11 differential gain, high input impedance, excellent CMRR
- **Active bandpass filter** — ×220 gain, 72–720 Hz passband
- **Total system gain: ×2420** from a single +5 V USB supply
- **Arduino firmware** — 500 SPS, 4th-order Butterworth IIR digital filter, moving-average envelope detection
- **Python visualiser** — real-time signal, envelope, and FFT plots with CSV data logging
- **Custom enclosure** — laser-cut acrylic plates + 3D-printed walls with Arduino Nano
- **Dual electrode support** — disposable wet Ag/AgCl and dry reusable band electrodes

---

## System Architecture

```
Skin Electrodes
      │
      ▼
Instrumentation Amplifier (×11)      ← LM324N U1A, U1B
      │
      ▼
Active Bandpass Filter (×220, 72–720 Hz)  ← LM324N U1C
      │
      ▼
Mid-Supply Reference (2.5 V)         ← LM324N U1D
      │
      ▼
Arduino Nano ADC (10-bit, 500 SPS)
      │
      ▼
IIR Digital Filter + Envelope Detector
      │
      ▼
Serial → Python Visualiser / CSV Logger
```

---

## Repository Contents

```
├── hardware/               # KiCad schematic, PCB layout files, and Gerbers
├── software/
│   ├── EMGEnvelop/         # Arduino firmware (.ino) + demo media
│   └── emg_visualiser.py   # Python real-time visualiser
├── simulation/             # LTspice simulation file (.asc) and Bode plot
├── enclosure/              # CAD files for enclosure (walls, top, bottom plates)
└── README.md
```

---

## Hardware

| Component | Value | Purpose |
|---|---|---|
| U1 | LM324N (DIP-14) | All 4 op-amp stages |
| R3, R6 | 130 Ω | ESD / RF protection |
| R1, R2, R4, R5, R7, R8 | 10 kΩ 1% | InAmp feedback |
| R9 | 220 Ω | BPF feedback |
| R10 | 1 kΩ | BPF input |
| C8 | 2.2 µF | High-pass cutoff (72 Hz) |
| C5 | 1 nF | Low-pass cutoff (720 Hz) |
| C9, C10 | 100 nF / 470 µF | Supply decoupling |
| MCU | Arduino Nano | ADC + serial |

---

## Firmware

The Arduino firmware samples at 500 SPS using a microsecond timer, applies a 4th-order Butterworth IIR bandpass filter (74.5–149.5 Hz), and computes a 60-sample moving-average envelope. Output is comma-separated `signal,envelope` over serial at 115200 baud.

```cpp
#define SAMPLE_RATE  500
#define BAUD_RATE    115200
#define INPUT_PIN    A0
#define BUFFER_SIZE  60
```

---

## Python Visualiser

```bash
pip install pyserial matplotlib numpy
python emg_visualiser.py
```

Change `PORT = 'COM10'` to your Arduino's port. Three live panels:
- **Filtered EMG signal** with VREF and threshold lines
- **Envelope** (0–100 ADC units)
- **Live FFT** spectrum up to 250 Hz

Data is auto-saved to `emg_data.csv`.

---

## Results

| Parameter | Calculated | Measured |
|---|---|---|
| Total gain | ×2420 | ×2420 ✓ |
| High-pass cutoff | 72 Hz | 72 Hz ✓ |
| Low-pass cutoff | 720 Hz | 720 Hz ✓ |
| Mid-supply reference | 2.500 V | 2.485 V ✓ |
| Quiescent current | < 15 mA | 11 mA ✓ |

---

## Enclosure

Three-part design:
- **Top + bottom plates** — laser-cut clear acrylic (full PCB visibility)
- **Side walls** — 3D-printed with cutouts for USB port and electrode connector
- **Microcontroller** — Arduino Nano (identical firmware, smaller form factor)
- **Dimensions** — ~100 mm × 55 mm × 25 mm

---

## Skills Involved

`Analog Circuit Design` `PCB Layout (KiCad)` `LTspice Simulation` `Arduino / C++` `Digital Signal Processing` `Python` `pyserial` `matplotlib` `CAD` `3D Printing` `Laser Cutting` `Biomedical Instrumentation` `LaTeX`

---

## License

MIT License — free to use, modify, and distribute with attribution.

---

## Author

**Kaustubh Singh Rautela**  
B.Tech ECE (2023–2027), USIC&T, GGSIPU  
Supervised by Dr. Vandana Nath, Professor, USIC&T, GGSIPU
