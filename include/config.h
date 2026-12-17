#ifndef TRANSMITTER_CONFIG_H
#define TRANSMITTER_CONFIG_H

#define CI constexpr uint16_t

#include <stdint.h>

struct Stick_axis {
    const uint16_t low = 0;
    //const uint16_t center = 0;
    const uint16_t high = 0;
    //Stick_axis(uint16_t l, uint16_t c, uint16_t h): low(l), center(c), high(h) {};

    Stick_axis(const uint16_t l, const uint16_t h): low(l), high(h) {};
};

struct Stick {
    const Stick_axis x;
    const Stick_axis y;
    Stick(Stick_axis x, Stick_axis y): x(x), y(y) {};
};

namespace config {
    // Pinbelegung Senderboard Rev B (hardware/senderboard/design.py prueft diese Datei).
    // Analoge Eingaenge als Analogkanal (analogRead(n)), digitale als Arduino-Pinnummer.
    namespace pins {
        constexpr uint8_t POTI_S1 = 0;      // A0 Reserve-Poti
        constexpr uint8_t MODEL = 1;        // A1 Drehschalter Modellwahl (Widerstandskette)
        constexpr uint8_t POTI_RX = 2;      // A2
        constexpr uint8_t POTI_LX = 3;      // A3
        constexpr uint8_t POTI_RY = 4;      // A4
        constexpr uint8_t POTI_LY = 5;      // A5
        constexpr uint8_t SWITCH_SB = 6;    // A6 3-Stufen rechts, 0 / 2,5 / 5 V
        constexpr uint8_t SWITCH_SA = 7;    // A7 3-Stufen links, 0 / 2,5 / 5 V

        // Schalter gegen GND, INPUT_PULLUP: gedrueckt = LOW
        constexpr uint8_t SWITCH_L1 = 1;    // D1/TX Schulter-Taster links, Richtung 1 (ueber R6 1k);
                                            //   deshalb kein Serial im Normalbetrieb, Upload nur in Mittelstellung
        constexpr uint8_t SWITCH_SC1 = 2;   // D2 3-Stufen links, Kontakt 1
        constexpr uint8_t SWITCH_SD2 = 3;   // D3 3-Stufen rechts, Kontakt 2
        constexpr uint8_t SWITCH_SC2 = 4;   // D4 3-Stufen links, Kontakt 2
        constexpr uint8_t SWITCH_L2 = 5;    // D5 Schulter-Taster links, Richtung 2
        constexpr uint8_t SWITCH_R = 6;     // D6 Schulterschalter rechts
        constexpr uint8_t SWITCH_SD1 = 9;   // D9 3-Stufen rechts, Kontakt 1

        constexpr uint8_t LED_LINK = 10;    // D10 Link-LED (HIGH = Empfaenger hat bestaetigt)

        constexpr uint8_t CE = 7;
        constexpr uint8_t CSN = 8;

    } // namespace pins

    // Modellwahl: Drehschalter 1x12, Kette 11 x 1k -> 0 .. 5 V in Stufen von 0,45 V (Stellung 1 = 0 V)
    constexpr uint8_t MODEL_COUNT = 12;
    // Funkadresse je Modell. Modell 0 = bisherige Adresse, vorhandene Empfaenger laufen weiter.
    constexpr uint8_t ADDRESS_LEN = 5;
    const uint8_t ADDRESSES[MODEL_COUNT][ADDRESS_LEN + 1] = {
        "00100", "00101", "00102", "00103", "00104", "00105",
        "00106", "00107", "00108", "00109", "00110", "00111",
    };

    namespace thresholds {
        //Raw thresholds; easier for editing
        //Ermittelte Limits (min/max) hier eintragen:
        CI lxMin = 0;
        //CI lxMiddle = 512;
        CI lxMax = 1023;

        CI lyMin = 0;
        //CI lyMiddle = 512;
        CI lyMax = 1023;

        CI rxMin = 0;
       // CI rxMiddle = 512;
        CI rxMax = 1023;

        CI ryMin = 0;
      //  CI ryMiddle = 512;
        CI ryMax = 1023;

        // 3-Stufen-Schalter analog (0 / 2,5 / 5 V = 0 / 512 / 1023)
        CI switchLow = 256;     // darunter: Stellung 0
        CI switchHigh = 768;    // darueber: Stellung 2

        //Thresholds grouped by Sticks, maybe easier/clearer to use?
        namespace sticks {
           // Stick left(Stick_axis(lxMin, lxMiddle, lxMax), Stick_axis(lyMin, lyMiddle, lyMax));
           // Stick right(Stick_axis(rxMin, rxMiddle, rxMax), Stick_axis(ryMin, ryMiddle, ryMax)
            Stick left(Stick_axis(lxMin, lxMax), Stick_axis(lyMin, lyMax));
            Stick right(Stick_axis(rxMin, rxMax), Stick_axis(ryMin, ryMax));
        } // namespace sticks

    } // namespace thresholds

} // namespace config

#endif
