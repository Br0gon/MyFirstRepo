#include "BlinkingLED.h"

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(buttons[i], INPUT_PULLUP);
    pinMode(leds[i], OUTPUT);
    digitalWrite(leds[i], LOW);
  }
  Serial.begin(SERIAL_SPEED);       // must match monitor_speed in platformio.ini file
  Serial.println("Program started");
}

void Led_Set(int n, bool state) {
    digitalWrite(leds[n], state);
}

void Show_Level(int level) {
	for (int i = 0; i < NUM_LEDS; i++) {
		Led_Set(i, (level >> (NUM_LEDS - 1 - i)) & 1);
	}
}

void loop() {
  for (int i = 0; i < 4; i++) {
    bool pressed = (digitalRead(buttons[i]) == LOW);
    digitalWrite(leds[i], pressed);
  }
}