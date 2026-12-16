//Arduino Nano Transmitter
#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>
#include "config.h"

namespace pins = config::pins;
namespace sticks = config::thresholds::sticks;

#define DEBUG false //Debug Variable for Logging. true: Serial auf USB; dann ist D1/TX kein Eingang mehr,
                    //der Schulter-Taster darf in Richtung 1 nicht benutzt werden (R6 begrenzt den Strom).

//Radio - Pins NRF24
RF24 radio(pins::CE, pins::CSN); // CE, CSN

//Data Package: Rohwerte aller Eingaenge plus gewaehltes Modell. Der Empfaenger entscheidet,
//was ein Schalter bedeutet. Muss im Empfaenger identisch und packed definiert sein (17 Byte, max. 32);
//auf einem ESP32 fuegt der Compiler ohne packed Fuellbytes ein.
struct __attribute__((packed)) Data_Package {
  uint8_t  model;   // 0..11, Stellung des Drehschalters

  uint16_t lx;      // Sticks 0..1023 (kalibriert, siehe config.h)
  uint16_t ly;
  uint16_t rx;
  uint16_t ry;
  uint16_t s1;      // Reserve-Poti roh 0..1023

  uint8_t  sa;      // 3-Stufen-Schalter: 0, 1 (Mitte), 2
  uint8_t  sb;
  uint8_t  sc;
  uint8_t  sd;

  uint8_t  lz;      // Schulter links (Taster, gefedert): 0 = Richtung 1, 1 = Mitte, 2 = Richtung 2
  uint8_t  rz;      // Schulter rechts: 1 = eingeschaltet
};
static_assert(sizeof(Data_Package) == 17, "Data_Package: Groesse muss zum Empfaenger und zur README passen");
//Datenpacket als "data" festlegen
Data_Package data;

uint8_t currentModel = 0xFF;   // erzwingt openWritingPipe beim ersten Durchlauf

//Helper Function to Constrain input between upper and lower limit
//(ignore any inputs that are strange)
void normalizeInput(uint16_t &input, const Stick_axis &limits) {
  input = constrain(input, limits.lower, limits.upper);
}

void mapFrom0To1024(uint16_t &input, const Stick_axis &limits) {
  input = map(input, limits.lower, limits.upper, 0, 1023);
}

//3-Stufen-Schalter analog: 0 V / 2,5 V / 5 V -> 0 / 1 / 2
uint8_t readSwitch3Analog(uint8_t pin) {
  uint16_t v = analogRead(pin);
  if (v < config::thresholds::switchLow) return 0;
  if (v > config::thresholds::switchHigh) return 2;
  return 1;
}

//3-Stufen-Schalter digital (EIN-AUS-EIN gegen GND, Pull-up): Kontakt 1 -> 0, keiner -> 1, Kontakt 2 -> 2
uint8_t readSwitch3Digital(uint8_t pin1, uint8_t pin2) {
  if (digitalRead(pin1) == LOW) return 0;
  if (digitalRead(pin2) == LOW) return 2;
  return 1;
}

//Taster/Schalter gegen GND: gedrueckt = 1
uint8_t readButton(uint8_t pin) {
  return digitalRead(pin) == LOW ? 1 : 0;
}

//Drehschalter 1x12: Kette 11 x 1k -> 0..5 V in 11 gleichen Stufen -> 0..11 (auf die naechste Stufe gerundet)
uint8_t readModel() {
  uint16_t v = analogRead(pins::MODEL);
  uint8_t m = (uint8_t)((v * (uint32_t)(config::MODEL_COUNT - 1) + 511) / 1023);
  return m < config::MODEL_COUNT ? m : config::MODEL_COUNT - 1;
}

//Debug Logging
void debugInputs(const String msg) {
   Serial.print(
    msg + ":  m: " + data.model +
    "   lx: " + data.lx +
    "   ly: " + data.ly +
    "   rx: " + data.rx +
    "   ry: " + data.ry +
    "   s1: " + data.s1 +
    "   sa/sb/sc/sd: " + data.sa + data.sb + data.sc + data.sd +
    "   lz: " + data.lz +
    "   rz: " + data.rz +
    "   |   "
  );
}

//---------------------------------------------------------------
//SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP SETUP
//----------------------------------------------------------------
void setup() {
  //Serial nur im Debug-Build: im Normalbetrieb ist D1/TX der Eingang fuer den Schulter-Taster
  if (DEBUG) {
    Serial.begin(9600);
    Serial.println();
    Serial.println("Program: RC-Transmitter");
    Serial.println("Setup - Start");
  }

  pinMode(pins::SWITCH_SC1, INPUT_PULLUP);
  pinMode(pins::SWITCH_SC2, INPUT_PULLUP);
  pinMode(pins::SWITCH_L1, INPUT_PULLUP);
  pinMode(pins::SWITCH_L2, INPUT_PULLUP);
  pinMode(pins::SWITCH_SD1, INPUT_PULLUP);
  pinMode(pins::SWITCH_SD2, INPUT_PULLUP);
  pinMode(pins::SWITCH_R, INPUT_PULLUP);
  pinMode(pins::LED_LINK, OUTPUT);
  digitalWrite(pins::LED_LINK, LOW);

  //Radio Starten
  bool init_status = radio.begin();
  if (DEBUG) {
    Serial.print("Radio Initialization: ");
    Serial.println(init_status ? "Success" : "Failed");
  }

  radio.setPALevel(RF24_PA_MAX);
  radio.stopListening();

  if (DEBUG) Serial.println("Setup - End");
}

//---------------------------------------------------------------------
//LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP LOOP
//---------------------------------------------------------------------
void loop() {
  //Modellwahl: bei Wechsel die Schreibadresse umstellen
  data.model = readModel();
  if (data.model != currentModel) {
    currentModel = data.model;
    radio.openWritingPipe(config::ADDRESSES[currentModel]);
    if (DEBUG) {
      Serial.print("Modell ");
      Serial.println(currentModel);
    }
  }

  //Pins Auslesen
  data.lx = analogRead(pins::POTI_LX);
  data.ly = analogRead(pins::POTI_LY);
  data.rx = analogRead(pins::POTI_RX);
  data.ry = analogRead(pins::POTI_RY);
  data.s1 = analogRead(pins::POTI_S1);
  data.sa = readSwitch3Analog(pins::SWITCH_SA);
  data.sb = readSwitch3Analog(pins::SWITCH_SB);
  data.sc = readSwitch3Digital(pins::SWITCH_SC1, pins::SWITCH_SC2);
  data.sd = readSwitch3Digital(pins::SWITCH_SD1, pins::SWITCH_SD2);
  data.lz = readSwitch3Digital(pins::SWITCH_L1, pins::SWITCH_L2);
  data.rz = readButton(pins::SWITCH_R);

  if (DEBUG) debugInputs("Raw Input");

  normalizeInput(data.lx, sticks::left.x);
  normalizeInput(data.ly, sticks::left.y);
  normalizeInput(data.rx, sticks::right.x);
  normalizeInput(data.ry, sticks::right.y);

  mapFrom0To1024(data.lx, sticks::left.x);
  mapFrom0To1024(data.ly, sticks::left.y);
  mapFrom0To1024(data.rx, sticks::right.x);
  mapFrom0To1024(data.ry, sticks::right.y);

  if (DEBUG) {
    debugInputs("Mapped Input");
    Serial.println();
  }
  //Daten senden; LED an, solange der Empfaenger bestaetigt
  bool ok = radio.write(&data, sizeof(Data_Package));
  digitalWrite(pins::LED_LINK, ok ? HIGH : LOW);
}
