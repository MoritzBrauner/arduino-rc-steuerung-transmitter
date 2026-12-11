//Arduino Nano Transmitter
#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>
#include "config.h"

namespace pins = config::pins; 
namespace sticks = config::thresholds::sticks; 

#define DEBUG false //Debug Variable for Logging

//Radio - Pins NRF24 
RF24 radio(pins::CE, pins::CSN); // CE, CSN

//Adresse 
const byte address[6] = "00100";

//Data Package 
struct Data_Package {
  uint16_t lx;
  uint16_t ly;
  uint8_t  lz;

  uint16_t rx;
  uint16_t ry;
  uint8_t  rz;
};
//Datenpacket als "data" festlegen
Data_Package data;

//Helper Function to Constrain input between upper and lower limit 
//(ignore any inputs that are strange)
void normalizeInput(uint16_t &input, const Stick_axis &limits) { 
  input = constrain(input, limits.lower, limits.upper);
}

void mapFrom0To1024(uint16_t &input, const Stick_axis &limits) {
  input = map(input, limits.lower, limits.upper, 0, 1023); 
}

//Debug Logging
void debugAnalogInputs(const String msg) {
   Serial.print(
    msg + ":  lx: " + data.lx +
    "   ly: " + data.ly +
    "   lz: " + data.lz +
    "   rx: " + data.rx +
    "   ry: " + data.ry +
    "   rz: " + data.rz +
    "   |   "
  );
}

//---------------------------------------------------------------
//SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP
//----------------------------------------------------------------
void setup() {
  Serial.begin(9600);
  Serial.println();
  Serial.println("Program: RC-Transmitter");
  Serial.println("Setup - Start");

  //Radio Starten 
  bool init_status = radio.begin();
  Serial.print("Radio Initialization: ");
  Serial.println(init_status ? "Success" : "Failed");

  radio.openWritingPipe(address);
  radio.setPALevel(RF24_PA_MAX);
  radio.stopListening();

  Serial.println("Setup - End");
}

//---------------------------------------------------------------------
//LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP
//--------------------------------------------------------------------- 
void loop() {
  //Pins Auslesen 
  data.lx = analogRead(pins::POTI_LX);
  data.ly = analogRead(pins::POTI_LY);
  data.lz = digitalRead(pins::SWITCH_L);
  data.rx = analogRead(pins::POTI_RX);
  data.ry = analogRead(pins::POTI_RY);
  data.rz = digitalRead(pins::SWITCH_R);

  if (DEBUG) debugAnalogInputs("Raw Input"); 

  normalizeInput(data.lx, sticks::left.x); 
  normalizeInput(data.ly, sticks::left.y); 
  normalizeInput(data.rx, sticks::right.x); 
  normalizeInput(data.ry, sticks::right.y);
  
  if (DEBUG) debugAnalogInputs("Normalized Input");

  mapFrom0To1024(data.lx, sticks::left.x); 
  mapFrom0To1024(data.ly, sticks::left.y);
  mapFrom0To1024(data.rx, sticks::right.x); 
  mapFrom0To1024(data.ry, sticks::right.y); 

  if (DEBUG) {
    debugAnalogInputs("Mapped Input");
    Serial.println();
  }
  //Daten senden 
  radio.write(&data, sizeof(Data_Package));
}
