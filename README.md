# 🚗 Driver Drowsiness Detection System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?style=for-the-badge&logo=opencv)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Latest-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-purple?style=for-the-badge)

**A real-time AI-powered driver safety monitoring system that detects drowsiness and yawning using computer vision and facial landmark analysis.**

</div>

---

## 📌 Overview

Driver fatigue is one of the leading causes of road accidents worldwide. This project implements a non-intrusive, real-time **Driver Drowsiness Detection System** using a standard webcam. It analyzes the driver's face using **MediaPipe Face Mesh** to compute **Eye Aspect Ratio (EAR)** and **Mouth Aspect Ratio (MAR)** — two biomechanical metrics that reliably indicate fatigue.

The system provides:
- 🔴 Instant visual **SLEEP ALERT** when eyes are closed for more than 5 seconds
- 🟠 **Yawn detection** trigger for sustained mouth opening
- 📊 Session analytics with **Fatigue Score** and **Driver Performance Score**
- 📁 Auto-generated **Excel and PNG reports** after each session

---

## ✨ Features

| Feature | Description |
|---|---|
| 👁️ **Eye Aspect Ratio (EAR)** | Detects eye closure using 6 MediaPipe landmarks per eye |
| 👄 **Mouth Aspect Ratio (MAR)** | Detects yawning using mouth landmark geometry |
| 😴 **Sleep Detection** | Triggers alert if eyes closed continuously for ≥ 5 seconds |
| 🥱 **Yawn Detection** | Triggers yawn event if mouth open for ≥ 2 seconds |
| 📈 **Session Logging** | Logs EAR, MAR, blink count, yawn events every 5-second window |
| 📊 **Fatigue Score** | Formula-based scoring combining EAR, MAR, yawns, and sleep events |
| 🏆 **Performance Score** | Driver performance rating: `Performance = 100 - FatigueScore` |
| 📁 **Report Export** | Excel report + 3 auto-generated PNG charts per session |

---

## 🧠 How It Works

```
Webcam Frame
     │
     ▼
MediaPipe Face Mesh (468 landmarks)
     │
     ├──► EAR (Eye Aspect Ratio)
     │         │
     │         ├── EAR < 0.22  →  Eye Closed
     │         └── Closed >= 5s  →  SLEEP ALERT 🔴
     │
     └──► MAR (Mouth Aspect Ratio)
               │
               ├── MAR > 2.0 & EAR < 0.3  →  Yawning
               └── Yawning >= 2s  →  YAWN ALERT 🟠
```

### Formulas

```
EAR = (‖p2-p6‖ + ‖p3-p5‖) / (2 × ‖p1-p4‖)
MAR = (‖top-bottom‖ / ‖left-right‖) × 10

FatigueScore = (1 - AvgEAR) × 50 + AvgMAR × 5 + Yawns × 10 + SleepDetected × 30
Performance  = clamp(100 - FatigueScore, 0, 100)
```

---

## 🗂️ Project Structure

```
MinorProject/
├── fasedetaction.py        # Main driver monitoring script
├── reports/                # Auto-generated after session
│   ├── driver_session.xlsx # Session data (EAR, MAR, scores)
│   ├── sleep_graph.png     # Sleep detection chart
│   ├── yawn_graph.png      # Yawn frequency chart
│   └── performance_graph.png # Driver performance trend
└── docs/
    └── frontend_prompt_report.md  # Frontend build specification
```

---

## 🛠️ Tech Stack

| Library | Purpose |
|---|---|
| **OpenCV** | Webcam capture, frame processing, visual overlays |
| **MediaPipe** | Real-time 468-point facial landmark detection |
| **NumPy** | Euclidean distance calculations for EAR/MAR |
| **Pandas** | Session data aggregation and Excel export |
| **Matplotlib** | Post-session graph generation |

---

## ⚙️ Installation

### Prerequisites
- Python 3.8+
- Webcam

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/driver-drowsiness-detection.git
cd driver-drowsiness-detection

# 2. Create a virtual environment
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Mac/Linux

# 3. Install dependencies
pip install opencv-python mediapipe numpy pandas matplotlib openpyxl

# 4. Run the system
python fasedetaction.py
```

---

## 🖥️ Usage

1. Run the script — your webcam will open automatically.
2. Look at the camera — the system begins monitoring in real time.
3. If your eyes close for **≥ 5 seconds**, a **red SLEEP ALERT** appears on screen.
4. If you **yawn for ≥ 2 seconds**, a yawn event is logged.
5. Press **ESC** to end the session.
6. Reports are automatically saved in the `reports/` folder.

---

## 📊 Detection Thresholds

| Parameter | Default | Description |
|---|---|---|
| `EAR_THRESHOLD` | 0.22 | Below this = eye is considered closed |
| `MAR_THRESHOLD` | 2.0 | Above this = mouth is considered open (yawn) |
| `SLEEP_TIME` | 5 seconds | Eyes must be closed this long to trigger sleep alert |
| `YAWN_TIME` | 2 seconds | Mouth must be open this long to count as a yawn |
| `CONSEC_FRAMES` | 2 | Minimum closed frames to count as a blink |
| `WINDOW` | 5 seconds | Analytics summarization interval |

---

## 📈 Sample Output

After a session, the following reports are generated:

- **`driver_session.xlsx`** — Table with `Time`, `AvgEAR`, `AvgMAR`, `Yawns`, `SleepDetected`, `FatigueScore`, `Performance`
- **`sleep_graph.png`** — Timeline of sleep events
- **`yawn_graph.png`** — Yawn frequency over time  
- **`performance_graph.png`** — Driver performance score (0–100) over the session

---

## 🔮 Future Roadmap

- [ ] Web dashboard (React + Flask WebSocket backend)
- [ ] Email/SMS alerts to fleet manager
- [ ] Multi-driver session tracking with driver name login
- [ ] Mobile app integration
- [ ] Sound alarm on sleep detection
- [ ] GPU acceleration for faster inference

---

## 👨‍💻 Author

**Mpart** — Minor Project, Computer Science Engineering  

---

## 📄 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for details.

---

## ⭐ Acknowledgements

- [MediaPipe](https://mediapipe.dev/) by Google for real-time facial landmark detection
- [OpenCV](https://opencv.org/) for computer vision primitives
- Soukupová & Čech (2016) for the original EAR-based blink detection research
