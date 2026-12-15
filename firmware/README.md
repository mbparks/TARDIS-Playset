# Flight Lights · TARDIS 55 A

Optional UNO R4 Minima controller for the 5.5-inch set. Power the board over USB. Verify the separate 5 V motor supply and common ground in wiring.csv before connecting the motor. Use only a 5 V 28BYJ-48 with its matched ULN2003 driver. A board with different pin markings, voltage or phase order requires review.

## Build

Open FlightLights/FlightLights.ino in Arduino IDE with Arduino UNO R4 Boards 1.6.0 installed. Select Arduino UNO R4 Minima. The equivalent CLI workflow from this directory is

```sh
arduino-cli core update-index
arduino-cli core install arduino:renesas_uno@1.6.0
arduino-cli compile --fqbn arduino:renesas_uno:minima FlightLights
arduino-cli board list
```

For bench testing, disconnect the motor supply and verify the board and port before using Upload. Rebuild from source when changing options. The binary under validation is build evidence for the named target.

## Operation

Power-up is dark. Release the normally open button if held during reset. A press starts a 1.8-second light pulse pattern and advances two phases at a time in the order AB, BC, CD, DA. One transition every 3.6 ms for 4096 transitions takes about 14.75 seconds. A press during the sequence cancels it after debouncing. The controller releases the coils on completion, cancel or a 20 s run timeout. Each press requires a release first. Timing is open loop. Gear ratio, slipped steps and follower weight can shift the final position. There is no automatic obstruction sensing or homing.

For lights with the handwheel, set kEnableMotor to false, recompile and omit the driver and motor. For powered operation, remove the wheel. First run the motor with the coupling disconnected. If the motor buzzes or stalls, disconnect motor power and check its phase order, supply and free motion before retrying. Keep the actuator and controller accessible. Do not handle the drive while powered.
