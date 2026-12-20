#include <Arduino.h>

const int mystop = 1000;

void setup() {
  pinMode(A0, OUTPUT);
  pinMode(A1, OUTPUT);

  Serial.begin(115200);          // must match monitor_speed in platformio.ini file
  Serial.println("Program started");
}

void loop() {
  Serial.println("LED0 on");
  digitalWrite(A0, HIGH);
  delay(mystop);
  Serial.println("LED0 off");
  digitalWrite(A0, LOW);
  delay(mystop);
  Serial.println("LED1 on");
  digitalWrite(A1, HIGH);
  delay(mystop);
  Serial.println("LED1 off");
  digitalWrite(A1, LOW);
  delay(mystop);
}