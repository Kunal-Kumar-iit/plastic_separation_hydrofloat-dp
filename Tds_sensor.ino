
#include <EEPROM.h>
#include "GravityTDS.h"
// #include "GravityGVU"
#define TdsSensorPin A1

GravityTDS gravityTds;

float temperature = 25;
float tdsValue = 0;

void setup()
{
    Serial.begin(115200);

    gravityTds.setPin(TdsSensorPin);
    gravityTds.setAref(5.0);       // Reference voltage: 5V
    gravityTds.setAdcRange(1024);  // 10-bit ADC for Arduino UNO
    gravityTds.begin();             // Initialize TDS sensor
}

void loop()
{
    // temperature = readTemperature();
    // Add a temperature sensor if available.

    gravityTds.setTemperature(temperature);
    gravityTds.update();            // Sample and calculate

    tdsValue = gravityTds.getTdsValue();

    Serial.println(tdsValue, 1);
    // Serial.println(" ppm");

    delay(1000);
}
