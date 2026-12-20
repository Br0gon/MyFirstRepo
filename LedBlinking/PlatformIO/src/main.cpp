#include <Arduino.h>

const int NUM_LEDS = 4;
const int NUM_BUTTONS = 4;

const uint8_t buttons[NUM_BUTTONS] = {D2, D4, D7, D8};
const uint8_t leds[NUM_LEDS] = {A0, A1, A2, A3};

void setup() {

  for (int i = 0; i < 4; i++) {
    pinMode(buttons[i], INPUT_PULLUP);
    pinMode(leds[i], OUTPUT);
    digitalWrite(leds[i], LOW);
  }
  
  Serial.begin(115200); // must match monitor_speed in platformio.ini file
  Serial.println("Program started");
}

void Led_Set(int n, bool state){
    digitalWrite(leds[n], state);
}

void show_level(int level) {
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