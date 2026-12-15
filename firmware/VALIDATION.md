# Rev A checks

The core's MINIMA variant pin table agrees with wiring.csv. D9 and D10 support PWM. A 1 kΩ resistor limits each LED branch to at most 5 mA at 5 V even before forward drop. The published pin maximum is 8 mA. Confirm total current on the particular receiver board including any module indicators. Each motor signal goes to a driver input. No actuator is powered from an I/O pin.

The target link passed on Linux. See validation/build.txt for versions, command, output and hashes. The official package archives were SHA-256 checked against the Arduino package index. The configuration is the FQBN in the compile command. No separate sketch profile is needed.

Run the logic tests with a C++17 compiler from this directory.

```sh
g++ -std=c++17 -Itest -Wall -Wextra -Werror test/flight.cpp -o /tmp/tardistest
/tmp/tardistest
```

Host tests use simulated input, time and output functions. See validation/host.txt. They cannot establish motor direction, PWM timing, interaction with physical loads or behavior on a real board. No bench run or upload has been performed. Confirm LEDs and cancellation with the driver unplugged, then test a free motor, then a coupled drive under observation. Remove power at the first sign of binding. Check the travel by hand before installing the motor.
