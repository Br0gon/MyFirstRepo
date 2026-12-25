#ifndef LEDDIMMING_H
#define LEDDIMMING_H

// Arduino Library
#include <Arduino.h>

// Constants
const int NUM_LEDS = 1;
const int NUM_BUTTONS = 2;
const int SERIAL_SPEED = 9600;      // must match monitor_speed in platformio.ini file

// Defines which pins are used on the board
const uint8_t leds[NUM_LEDS] = {A0};
const uint8_t buttons[NUM_BUTTONS] = {D2, D7};

#endif