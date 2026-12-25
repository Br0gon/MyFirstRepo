#include "LedDimming.h"

const int STEP_SIZE = 25;          // change this to set the increase/dececrease per press

int x = 0;
bool upWasPressed = false;
bool downWasPressed = false;

// Setup/Initialization
void setup() {
  // Initializes LED(s)
  for (int i = 0; i < NUM_LEDS; i++) {
    pinMode(leds[i], OUTPUT);
    digitalWrite(leds[i], LOW);
  }

  // Initializes button(s)
  for (int i = 0; i < NUM_BUTTONS; i++) {
    pinMode(buttons[i], INPUT_PULLUP);
  }

  // The reason there are seperate initilization loops for buttons and leds is so
  // that each loop runs the exact correct amounts of times

  Serial.begin(SERIAL_SPEED);       // must match monitor_speed in platformio.ini file
  Serial.println("Program started");
}

void loop() {
  bool upPressed = (digitalRead(buttons[0]) == LOW);      // First button, it brightnens the LED
  bool downPressed = (digitalRead(buttons[1]) == LOW);    // Second button, it dims the LED

  if (upPressed && !upWasPressed) {
    x += STEP_SIZE;
    if (x > 255) {            // wraps to off
      x = 0;
    }
    analogWrite(leds[0], x);
  }

  if (downPressed && !downWasPressed) {
    x -= STEP_SIZE;
    if (x < 0) {             // wraps to on
      x = 255; 
    }
    analogWrite(leds[0], x);
  }

  upWasPressed = upPressed;
  downWasPressed = downPressed;
  Serial.println(x); 
  delay(25);                // simple debounce
}