// Host test shim. Excluded from the Arduino sketch folder.
#pragma once
#include <cstdint>
#include <cassert>
constexpr int INPUT_PULLUP=2,OUTPUT=1,HIGH=1,LOW=0;
uint64_t sim=0;
int out[20]={},button=HIGH;
uint32_t micros() {return uint32_t(sim);}
uint32_t millis() {return uint32_t(sim/1000);}
void pinMode(int,int){}
int digitalRead(int pin){assert(pin==2);return button;}
void digitalWrite(int pin,int v){assert(pin>=4 && pin<=7);out[pin]=v;}
void analogWrite(int pin,int v){assert(pin==9||pin==10);assert(v>=0 && v<=255);out[pin]=v;}
