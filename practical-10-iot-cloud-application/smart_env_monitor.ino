#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT22
#define GAS_PIN A0
#define ALERT_LED 14

const char* WIFI_SSID = "Campus_IoT_WiFi";
const char* WIFI_PASS = "iot_password";
const char* CLOUD_URL = "http://192.168.1.50:8090/api/telemetry";

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(115200);
  pinMode(ALERT_LED, OUTPUT);
  dht.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }
}

void loop() {
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();
  int airQuality = analogRead(GAS_PIN);

  if (!isnan(temperature) && !isnan(humidity)) {
    bool alert = (temperature > 35.0) || (airQuality > 450);
    digitalWrite(ALERT_LED, alert ? HIGH : LOW);

    if (WiFi.status() == WL_CONNECTED) {
      WiFiClient client;
      HTTPClient http;
      http.begin(client, CLOUD_URL);
      http.addHeader("Content-Type", "application/json");
      String payload = "{\"device_id\":\"esp8266-lab-01\",\"temperature_c\":" + String(temperature, 2) +
                       ",\"humidity_pct\":" + String(humidity, 2) +
                       ",\"air_quality_ppm\":" + String(airQuality) + "}";
      http.POST(payload);
      http.end();
    }
  }
  delay(10000);
}
