# Autonomous Bot for Fire Monitoring and Prevention

An intelligent autonomous robotic system designed to support fire response operations by collecting real-time environmental data, generating thermal heatmaps, and providing actionable intelligence to firefighting teams.

---

## Project Vision

### Problem Statement

Fire hazards in residential complexes, industrial facilities, and large workplaces continue to pose significant threats to human life and property. Traditional fire response mechanisms only detect the presence of fire but fail to provide real-time insights into its spread, intensity, and associated hazards.

**Major Challenges:**
- Delayed emergency response in large campuses
- Difficulty locating trapped victims due to smoke, debris, and poor visibility
- Lack of real-time environmental data (thermal gradients, humidity pockets, CO concentration)
- Architectural constraints that hinder rescue operations

### System Vision

This project aims to build a **building-integrated intelligent fire response ecosystem** using robotics, sensing, and real-time data analytics.

**Core Objectives:**
- ✓ Detect hotspots and hazardous regions instantly
- ✓ Generate real-time heatmaps with thermal and humidity gradients
- ✓ Predict victim probability zones using sensor anomalies
- ✓ Enable fast and autonomous robotic deployment
- ✓ Support firefighters with detailed environmental intelligence
- ✓ Analyze fire accident data to aid in better building planning
---

## Prototype Implementation

This repository contains a **proof-of-concept prototype** demonstrating the feasibility of autonomous environmental data collection and heatmap generation using low-cost components.

### System Workflow

The full system is designed in three phases:

**Phase 1 - Autonomous Deployment**: Upon fire detection, multi-terrain robots (drones, ground bots, ceiling-mounted robots) are deployed dynamically based on building layout

**Phase 2 - Environmental Data Acquisition**: Robots collect real-time data including temperature, humidity, CO levels, vibration/motion cues, and structural integrity signals

**Phase 3 - Data Processing & Heatmap Generation**: Data is aggregated into unified heatmaps showing hotspots, humidity pockets, victim probability clusters, and hazard progression

### Prototype Components

This simplified prototype consists of three main components:
1. **ESP32-based line-following robot** (`main.ino`) - Hardware control and data collection
2. **Web dashboard** - Real-time data monitoring and browser-based storage
3. **Python analyzer** (`analyzer.py`) - Post-processing and heatmap generation

---

## Technical Documentation

## Hardware Components

- **ESP32 microcontroller** - Main controller with WiFi capabilities for data transmission
- **TCS3200 color sensor** - Detects orange markers for localization and line colors for navigation
- **DHT11 sensor** - Measures temperature and humidity at each checkpoint
- **2x IR sensors** - Line detection for autonomous navigation (left and right)
- **L298N motor driver** - H-bridge motor controller for two DC motors
- **DC gear motors (2x)** - Differential drive system for robot movement

### Pin Configuration

| Component | Pin |
|-----------|-----|
| DHT11 | GPIO 27 |
| Motor Driver (ENA) | GPIO 18 |
| Motor Driver (IN1) | GPIO 4 |
| Motor Driver (IN2) | GPIO 16 |
| Motor Driver (ENB) | GPIO 19 |
| Motor Driver (IN3) | GPIO 17 |
| Motor Driver (IN4) | GPIO 5 |
| TCS3200 (S0) | GPIO 21 |
| TCS3200 (S1) | GPIO 22 |
| TCS3200 (S2) | GPIO 23 |
| TCS3200 (S3) | GPIO 25 |
| TCS3200 (Out) | GPIO 26 |
| IR Sensor 1 (Left) | GPIO 32 |
| IR Sensor 2 (Right) | GPIO 33 |

## System Architecture

### Track Setup
- **6×4 grid** of 10×10 cm squares representing the monitoring environment
- **Black line path** on white background following the perimeter (simulates navigation path)
- **16 orange markers** placed at peripheral squares in clockwise order (starting from top-left)
- Each marker represents a data collection checkpoint where the robot samples environmental conditions

### Environment Setup

<p align="center">
  <img src="environment.png" alt="Prototype Environment" width="600"/>
  <br>
  <em>Figure: Prototype environment - Rectangular track with white strips on black background for line-following guidance</em>
</p>

A rectangular track is created using white strips on a black background to guide the line-following robot without relying on complex vision processing. This simplified approach allows the robot to focus computational resources on environmental sensing rather than navigation.

### Localization Mechanism

Due to noisy IMU data and absence of encoders in this prototype, **orange color patches** are placed strategically along the path. The color sensor detects these patches and updates the robot's virtual position, enabling accurate data-to-location mapping without expensive odometry systems.

### Operation Flow

1. **Line Following**: Robot uses two IR sensors to follow a black line
   - Base speed: 120 PWM
   - Speed boost: +80 PWM when sensor detects deviation
   
2. **Marker Detection**: Color sensor identifies orange markers
   - Stops for 5 seconds at each marker
   - Collects temperature and humidity readings
   - Increments counter for tracking position

3. **Data Collection**: 
   - DHT11 samples temperature/humidity every 800ms
   - Data sent to web dashboard via WiFi
   - Stored in browser localStorage as nested arrays

4. **Post-Processing**: Python script generates heatmaps from collected data

## Software Components

### 1. Robot Firmware (`main.ino`)

**Features:**
- Line-following algorithm with adaptive speed control
- Color detection (RED/BLACK/WHITE)
- Temperature/humidity monitoring
- WiFi Access Point mode
- Web server with real-time dashboard

**WiFi Configuration:**
- SSID: `ESP32_LineBot`
- Password: `12345678`
- Default IP: `192.168.4.1`

**Color Detection Thresholds:**
- **Orange (RED)**: R < 40, G > 60, B > 50
- **Black**: R > 150, G > 150, B > 130
- **White**: R < 30, G < 30, B < 25

### 2. Web Dashboard

Access at `http://192.168.4.1` after connecting to the ESP32 WiFi network.

**Displays:**
- Current red square count (position marker)
- Real-time temperature (°C)
- Real-time humidity (%)
- Data automatically saved to browser localStorage

**Data Storage Format:**
```javascript
[
  [],                    // Position 1 (empty if no readings)
  [[28.7, 60]],         // Position 2 (one reading: [temp, humidity])
  [[28.7, 60], [28.7, 60], ...], // Position 3 (multiple readings)
  ...
]
```

### 3. Data Analyzer (`analyzer.py`)

Post-processes collected data and generates visualizations.

**Features:**
- Loads data from `data.js` file
- Normalizes data to 16 positions (fills missing data intelligently)
- Maps data to 6×4 grid peripheral squares
- Generates three visualizations:
  - Grid with numbered peripheral positions
  - Temperature heatmap
  - Humidity heatmap

**Usage:**
```bash
python analyzer.py
```

**Output Files:**
- `grid.png` - Grid layout with numbered positions (1-16)
- `temperature_heatmap.png` - Temperature distribution
- `humidity_heatmap.png` - Humidity distribution

**Requirements:**
```bash
pip install matplotlib numpy
```

## Setup Instructions

### 1. Hardware Assembly
1. Connect all sensors and motors according to pin configuration
2. Ensure DHT11 has proper pull-up resistor if required
3. Power ESP32 and motor driver appropriately
4. Calibrate color sensor in your lighting conditions

### 2. Upload Firmware
1. Install Arduino IDE with ESP32 board support
2. Install required libraries:
   - WiFi (built-in)
   - WebServer (built-in)
   - DHT sensor library
3. Open `main.ino` and upload to ESP32

### 3. Prepare Track
1. Create 6×4 grid of 10×10 cm squares on a flat surface
2. Draw black line path around perimeter on white background (or use white tape on black surface)
3. Place 16 orange color patches at peripheral squares in clockwise order starting from top-left
4. Ensure adequate and consistent lighting for color sensor accuracy

### 4. Data Collection
1. Power on the robot
2. Connect to WiFi network `ESP32_LineBot` (password: `12345678`)
3. Open browser to `http://192.168.4.1`
4. Place robot at starting position (square 1, top-left)
5. Robot will automatically follow line and collect data
6. Monitor progress via web dashboard

### 5. Export and Analyze Data
1. Open browser developer console (F12) while viewing the dashboard
2. Export localStorage data:
   ```javascript
   console.log(JSON.stringify(JSON.parse(localStorage.getItem('dataArray'))))
   ```
3. Copy the output array to `data.js` file in the project directory
4. Run analyzer to generate heatmaps:
   ```bash
   python analyzer.py
   ```
5. View generated visualizations:
   - `grid.png` - Grid layout with numbered positions
   - `temperature_heatmap.png` - Thermal distribution map
   - `humidity_heatmap.png` - Humidity distribution map

<p align="center">
  <img src="temperature_heatmap.png" alt="Temperature Heatmap" width="400"/>
  <img src="humidity_heatmap.png" alt="Humidity Heatmap" width="400"/>
  <br>
  <em>Figure: Sample temperature and humidity heatmaps generated from collected data</em>
</p>

The heatmaps provide visual representation of environmental conditions, enabling quick identification of hotspots (potential fire zones) and humidity pockets (steam/water presence), which are critical for firefighting strategy and victim location prediction.

## Data Normalization

The analyzer intelligently handles incomplete data:
- **Empty positions**: Filled with data from nearest non-empty neighbor
- **Missing positions**: Extended to 16 using first valid readings
- **Extra positions**: Truncated to first 16

## Customization

### Adjust Speed
Modify in `main.ino`:
```cpp
const int BASE_SPEED = 120;  // Base movement speed
const int BOOST = 80;        // Speed correction boost
```

### Change Stop Duration
Modify in `main.ino`:
```cpp
delay(5000);  // Stop for 5 seconds at orange marker
```

### Adjust Grid Size
Modify in `analyzer.py`:
```python
GRID_WIDTH = 6    # Number of columns
GRID_HEIGHT = 4   # Number of rows
SQUARE_SIZE = 10  # Size in cm
```

### Color Calibration
Adjust thresholds in `detectColor()` function based on your lighting and marker colors.

## Troubleshooting

**Robot doesn't follow line:**
- Check IR sensor connections
- Verify line is sufficiently dark
- Adjust BASE_SPEED and BOOST values

**Orange markers not detected:**
- Calibrate color sensor by checking serial output
- Adjust RGB thresholds in `detectColor()`
- Ensure adequate lighting

**No WiFi connection:**
- Verify ESP32 is powered properly
- Check SSID/password in code
- Reset ESP32 and reconnect

**Heatmap generation fails:**
- Install matplotlib and numpy: `pip install matplotlib numpy`
- Verify `data.js` format is correct
- Check console output for specific errors

## Project Structure

```
diy/
├── main.ino              # ESP32 firmware (Arduino)
├── data.js               # Collected data (exported from browser)
├── analyzer.py           # Post-processing script
├── grid.png              # Generated grid visualization
├── temperature_heatmap.png   # Generated temperature heatmap
├── humidity_heatmap.png      # Generated humidity heatmap
└── README.md             # This file
```

## Future Enhancements

To improve reliability and performance, the following enhancements are planned:

### Navigation Improvements
- PID control for smoother line following
- 5-7 IR sensor array for complex path detection
- Advanced obstacle avoidance algorithms

### Precision Odometry
- Integration of wheel encoders
- IMU fusion for drift-free localization
- Kalman filtering for accuracy
- Real-time position correction

### Sensor Upgrades
- High-precision temperature sensors
- Industrial humidity/steam detectors
- CO and smoke sensors for comprehensive hazard detection
- Structural integrity monitoring sensors

### Multi-Robot Coordination
- Implement swarm exploration algorithms
- Enable parallel mapping of large buildings
- Distributed sensing and data fusion
- Autonomous robot fleet management

### System Integration
- Automatic data export from browser to file
- Real-time heatmap updates on web dashboard
- Support for larger and irregular grid sizes
- Battery level monitoring and charging automation
- SD card logging for offline data storage
- Building information system integration

---

## Conclusion

This work presents a **scalable and intelligent autonomous fire monitoring system** capable of significantly reducing response time and enhancing rescue efficiency. Through real-time sensing, autonomous navigation, and heatmap visualization, the system provides critical environmental insights to firefighting teams.

The prototype successfully demonstrates:
- Autonomous navigation using line-following
- Accurate localization using color-based markers
- Real-time environmental data collection
- Web-based monitoring and data logging
- Automated heatmap generation for hazard visualization

With future improvements in navigation, sensing, and coordination, such systems can become fundamental to **next-generation fire safety infrastructure**, ultimately saving lives and property through intelligent, rapid response capabilities.

---

## Project Structure

```
diy/
├── main.ino                      # ESP32 firmware (Arduino)
├── data.js                       # Collected data (exported from browser)
├── analyzer.py                   # Post-processing script
├── grid.png                      # Generated grid visualization
├── temperature_heatmap.png       # Generated temperature heatmap
├── humidity_heatmap.png          # Generated humidity heatmap
└── README.md                     # This file
```

## License

This project is open-source. Feel free to modify and adapt for your needs.

## Repository

**FIREMAP** - [PraneetDixit](https://github.com/PraneetDixit/FIREMAP)
