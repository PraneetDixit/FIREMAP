#include <WiFi.h>
#include <WebServer.h>
#include "DHT.h"

// ------------------- WiFi Setup -------------------
const char* ssid = "ESP32_LineBot";
const char* password = "12345678";
WebServer server(80);

// ------------------- DHT Setup -------------------
#define DHTPIN 27
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

// ------------------- Global Variables -------------------
int redCounter = 0;
bool redDetected = false;
float temperature = 0.0;
float humidity = 0.0;

// ------------------- Motor Driver Pins -------------------
const int ENA = 18;
const int IN1 = 4;
const int IN2 = 16;
const int ENB = 19;
const int IN3 = 17;
const int IN4 = 5;

// ------------------- PWM Setup -------------------
const int CH_A = 0;
const int CH_B = 1;
const int PWM_FREQ = 5000;
const int PWM_RES = 8;

// ------------------- TCS3200 Pins -------------------
#define S0 21
#define S1 22
#define S2 23
#define S3 25
#define sensorOut 26

// ------------------- IR Sensors -------------------
#define IR1 32
#define IR2 33

// ------------------- Color Sensor Variables -------------------
int redPW = 0, greenPW = 0, bluePW = 0;

// ------------------- Line Follower Parameters -------------------
const int BASE_SPEED = 120;
const int BOOST = 80;

// ------------------- Function Declarations -------------------
int getColorPW(int s2State, int s3State);
void readColor();
String detectColor();
void driveMotors(int leftSpeed, int rightSpeed);
void stopMotors();

// ------------------- SETUP -------------------
void setup() {
  Serial.begin(115200);

  // Motor setup
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  ledcSetup(CH_A, PWM_FREQ, PWM_RES);
  ledcSetup(CH_B, PWM_FREQ, PWM_RES);
  ledcAttachPin(ENA, CH_A);
  ledcAttachPin(ENB, CH_B);

  // Color sensor setup
  pinMode(S0, OUTPUT);
  pinMode(S1, OUTPUT);
  pinMode(S2, OUTPUT);
  pinMode(S3, OUTPUT);
  pinMode(sensorOut, INPUT);
  digitalWrite(S0, HIGH);
  digitalWrite(S1, LOW);

  // IR sensors
  pinMode(IR1, INPUT);
  pinMode(IR2, INPUT);

  // DHT sensor
  dht.begin();

  // WiFi Access Point
  WiFi.softAP(ssid, password);
  IPAddress IP = WiFi.softAPIP();
  Serial.println("WiFi started!");
  Serial.print("SSID: "); Serial.println(ssid);
  Serial.print("IP: "); Serial.println(IP);

  // Serve main webpage
  server.on("/", []() {
    String html = R"rawliteral(
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="UTF-8">
        <title>ESP32 Line Follower Dashboard</title>
        <style>
          body { font-family: Arial; text-align: center; background: #f5f5f5; }
          h2 { color: #333; }
          #status { margin-top: 20px; font-size: 18px; }
        </style>
      </head>
      <body>
        <h2>ESP32 Line Follower Dashboard</h2>
        <div id="status">Connecting...</div>
        <script>
          async function fetchData() {
            try {
              const res = await fetch('/data');
              const data = await res.json();

              const redCount = data.redCount;
              const temperature = data.temperature;
              const humidity = data.humidity;

              // Get existing dataArray or initialize
              let dataArray = JSON.parse(localStorage.getItem('dataArray')) || [];

              // Ensure array has enough subarrays
              while (dataArray.length <= redCount) {
                dataArray.push([]); // new segment
              }

              // Add new [temp, hum] reading
              dataArray[redCount].push([temperature, humidity]);

              // Save to localStorage
              localStorage.setItem('dataArray', JSON.stringify(dataArray));

              document.getElementById("status").innerHTML =
                `<b>Red Squares:</b> ${redCount}<br>
                 <b>Temperature:</b> ${temperature.toFixed(1)} °C<br>
                 <b>Humidity:</b> ${humidity.toFixed(1)} %<br>
                 <small>Data stored in browser localStorage.</small>`;

              console.log("dataArray:", dataArray);
            } catch (err) {
              console.error("Fetch error:", err);
              document.getElementById("status").innerText = "Error fetching data.";
            }
          }

          // Fetch data every 3 seconds
          setInterval(fetchData, 3000);
          fetchData();
        </script>
      </body>
      </html>
    )rawliteral";
    server.send(200, "text/html", html);
  });

  // JSON endpoint for data
  server.on("/data", []() {
    String json = "{";
    json += "\"redCount\":" + String(redCounter) + ",";
    json += "\"temperature\":" + String(temperature, 2) + ",";
    json += "\"humidity\":" + String(humidity, 2);
    json += "}";
    server.send(200, "application/json", json);
  });

  server.begin();
  Serial.println("Setup complete.");
}

// ------------------- COLOR SENSOR FUNCTIONS -------------------
int getColorPW(int s2State, int s3State) {
  digitalWrite(S2, s2State);
  digitalWrite(S3, s3State);
  return pulseIn(sensorOut, LOW);
}

void readColor() {
  redPW = getColorPW(LOW, LOW);
  greenPW = getColorPW(HIGH, HIGH);
  bluePW = getColorPW(LOW, HIGH);
}

String detectColor() {
  readColor();
  if (redPW < 40 && greenPW > 60 && bluePW > 50) return "RED";
  if (redPW > 150 && greenPW > 150 && bluePW > 130) return "BLACK";
  if (redPW < 30 && greenPW < 30 && bluePW < 25) return "WHITE";
  return "UNKNOWN";
}

// ------------------- MOTOR FUNCTIONS -------------------
void driveMotors(int leftSpeed, int rightSpeed) {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  leftSpeed = constrain(leftSpeed, 0, 255);
  rightSpeed = constrain(rightSpeed, 0, 255);
  ledcWrite(CH_A, leftSpeed);
  ledcWrite(CH_B, rightSpeed);
}

void stopMotors() {
  ledcWrite(CH_A, 0);
  ledcWrite(CH_B, 0);
}

// ------------------- MAIN LOOP -------------------
void loop() {
  server.handleClient();

  // DHT reading every 2s
  static unsigned long lastDHT = 0;
  if (millis() - lastDHT > 800) {
    lastDHT = millis();
    temperature = dht.readTemperature();
    humidity = dht.readHumidity();
  }

  int irLeft = digitalRead(IR1);
  int irRight = digitalRead(IR2);
  String color = detectColor();

  // Detect new red square (count once per square)
  if (color == "RED" && !redDetected) {
    redDetected = true;
    redCounter++;
    Serial.printf("Red square #%d detected!\n", redCounter);
    stopMotors();
    delay(5000);
  }

  // Resume after red detection
  if ((color != "RED") || (color == "RED" && redDetected)) {
    redDetected = false;
    int leftSpeed = BASE_SPEED;
    int rightSpeed = BASE_SPEED;
    if (irLeft == HIGH) leftSpeed += BOOST;
    if (irRight == HIGH) rightSpeed += BOOST;
    driveMotors(leftSpeed, rightSpeed);
  }

  delay(100);
}
