#include <cstdio>
#include "../FlightLights/FlightLights.ino"
void runMs(uint32_t ms) {for (uint32_t i=0;i<10*ms;i++){sim+=100;loop();}}
bool off(){return !flying && !(out[4]||out[5]||out[6]||out[7]||out[9]||out[10]);}
void test(uint64_t at){
  sim=at;button=LOW;setup();runMs(100);assert(off());
  button=HIGH;runMs(50);button=LOW;runMs(9);button=HIGH;runMs(32);assert(off());
  button=LOW;runMs(40);assert(flying && stepCount && out[9]>0);
  assert(out[4]+out[5]+out[6]+out[7]==2);
  button=HIGH;runMs(80);button=LOW;runMs(50);assert(off());
  runMs(500);assert(off());button=HIGH;runMs(50);button=LOW;runMs(100);
  runMs(15000);assert(stepCount==4096 && off());runMs(300);assert(off());
  button=HIGH;runMs(50);button=LOW;runMs(80);assert(flying);
  sim+=21000000;loop();assert(off());
}
int main(){test(0);test(4294967296ULL-1000000);test(4294967296000ULL-1000000);
 puts("PASS  Startup with held button, debounce, start, phase/LED activity, cancel, hold, full run, output release, timeout, micros and millis wrap.");}
