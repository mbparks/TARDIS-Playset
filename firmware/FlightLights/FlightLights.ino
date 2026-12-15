// TARDIS / 55 A. Arduino UNO R4 Minima. No external libraries.
// Pin order follows IN1, IN2, IN3, IN4 on the ULN2003 driver board.
// A button press runs a bounded flight. A second press cancels it.
#include <Arduino.h>
constexpr uint8_t kButton = 2, kBeacon = 9, kTime = 10;
constexpr uint8_t kDriver[4] = {4,5,6,7};
constexpr uint8_t kPhases[4] = {0x03,0x06,0x0c,0x09};
constexpr uint32_t kDebounceMs = 30, kStepUs = 3600, kTimeoutMs = 20000;
constexpr uint16_t kSteps = 4096;  // roughly two turns, depending on gearing
constexpr bool kEnableMotor = true;  // false for lighting only
bool rawButton=false, pressed=false, flying=false;
uint32_t changedAt=0, flightAt=0, steppedAt=0;
uint16_t stepCount=0;
uint8_t phaseIndex=0;
void phases(uint8_t mask) {
  for(uint8_t j=0;j<4;j++) digitalWrite(kDriver[j], (mask & (1u<<j)) ? HIGH : LOW);
}
void parkFlight() {
  phases(0);
  analogWrite(kTime,0);
  analogWrite(kBeacon,0);
  flying=false;
}
void setup() {
  pinMode(kButton,INPUT_PULLUP);
  for (uint8_t pin:kDriver) {pinMode(pin,OUTPUT); digitalWrite(pin,LOW);}
  pinMode(kBeacon,OUTPUT); pinMode(kTime,OUTPUT);
  rawButton=pressed=(digitalRead(kButton)==LOW);
  changedAt=millis();
  parkFlight();
}
void loop() {
  const uint32_t ms=millis(), us=micros();
  const bool sample=(digitalRead(kButton)==LOW);
  if (rawButton!=sample) { changedAt=ms; rawButton=sample; }
  if (rawButton!=pressed && uint32_t(ms-changedAt)>=kDebounceMs) {
    pressed=rawButton;
    if (pressed) {
      if (flying) {parkFlight();return;}
      flightAt=ms;steppedAt=us;stepCount=0;flying=true;
    }
  }
  if (!flying) return;
  const uint32_t age=ms-flightAt;
  if (age>=kTimeoutMs) {parkFlight();return;}
  if (uint32_t(us-steppedAt)<kStepUs) return;
  steppedAt=us; // do not catch up with bursts after delays
  if (stepCount>=kSteps) {parkFlight();return;}
  if (kEnableMotor) phases(kPhases[phaseIndex]);
  phaseIndex=(phaseIndex+1u)&3u;
  const uint16_t p=age%1800u;
  const uint16_t rise=p<=900u?p:1800u-p;
  analogWrite(kBeacon,15u+rise*240u/900u);
  analogWrite(kTime,64u+rise*176u/900u);
  ++stepCount;
}
