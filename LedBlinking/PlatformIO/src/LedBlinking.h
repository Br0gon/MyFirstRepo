#ifndef LEDBLINKING_H
#define LEDBLINKING_H

// Arduino Library
#include <Arduino.h>

// Constants
const int NUM_LEDS = 4;
const int NUM_BUTTONS = 4;
const int SERIAL_SPEED = 115200;

// Defines which pins are used on the board
const uint8_t buttons[NUM_BUTTONS] = {D2, D4, D7, D8};
const uint8_t leds[NUM_LEDS] = {A0, A1, A2, A3};

// Function prototypes
void Led_Set(int n, bool state);
void Show_Level(int level);

#endif