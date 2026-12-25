#include "LedDimming.h"

const int STEP_SIZE = 25;          // change this to set the increase per press

int x = 0;
bool upWasPressed = false;
bool downWasPressed = false;

// Setup/Initialization
void setup() {
  for (int i = 0; i < NUM_LEDS; i++) {
    pinMode(leds[i], OUTPUT);
    digitalWrite(leds[i], LOW);
    pinMode(buttons[i], INPUT_PULLUP);
  }
  Serial.begin(SERIAL_SPEED);       // must match monitor_speed in platformio.ini file
  Serial.println("Program started");
}

void loop() {
  bool upPressed = (digitalRead(buttons[0]) == LOW);
  bool downPressed = (digitalRead(buttons[1]) == LOW);

  if (upPressed && !upWasPressed) {
    x += STEP_SIZE;
    if (x > 255) {            // wraps to off
      x = 0;
    }
    analogWrite(leds[0], x);
  }

  if (downPressed && !downWasPressed) {
    x -= STEP_SIZE;
    if (x < 0) {             // stops at off
      x = 255; 
    }
    analogWrite(leds[0], x);
  }

  upWasPressed = upPressed;
  downWasPressed = downPressed;
  Serial.println(x);
  delay(20);                // simple debounce
}