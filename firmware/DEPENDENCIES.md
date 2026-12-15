# Board and dependencies

Arduino CLI 1.6.0, arduino:renesas_uno 1.6.0, GNU Arm Embedded 7-2017q4. Install the board package through Boards Manager or CLI. It supplies the runtime, compiler and transitive tools. No peripheral libraries are needed. The sketch uses Arduino GPIO calls, PWM, millis and micros. The core root license is reproduced in Arduino-core-license.txt. Other components retain upstream terms. Sources reviewed 14 December 2026.

- [Arduino core and variants](https://github.com/arduino/ArduinoCore-renesas) and [official package index](https://downloads.arduino.cc/packages/package_index.json)
- [UNO R4 Minima pinout](https://docs.arduino.cc/5e218c7ed3622cbd09ab25357c345b84/ABX00080-full-pinout.pdf) and [datasheet](https://docs.arduino.cc/resources/datasheets/ABX00080-datasheet.pdf)
- [5 V motor reference](https://www.mouser.com/datasheet/2/813/step_motor_5v_28byj48_datasheet-3412809.pdf) and [shaft and flange drawing](https://files.omc-stepperonline.com/28BYJ-48_Full_Datasheet.pdf)
- [ULN2003A inputs](https://www.ti.com/product/ULN2003A)
