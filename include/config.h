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
    namespace pins {
        constexpr uint8_t POTI_LX = 0; 
        constexpr uint8_t POTI_LY = 1;

        constexpr uint8_t SWITCH_L = A2; 

        constexpr uint8_t POTI_RX = 3; 
        constexpr uint8_t POTI_RY = 4; 
        
        constexpr uint8_t SWITCH_R = A5; 

        constexpr uint8_t CE = 7; 
        constexpr uint8_t CSN = 8; 
        
    } // namespace pins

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