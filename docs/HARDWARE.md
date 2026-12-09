# Hardware

Arduino Uno R3, HC-SR04, common-cathode 5161AS seven-segment display, 4×4 tactile keypad, breadboard, jumper wires and individual current-limiting resistors for display segments.

| HC-SR04 | Arduino |
|---|---|
| VCC | 5 V |
| GND | GND |
| TRIG | D9 |
| ECHO | D10 |

| Display segment | Arduino |
|---|---|
| A | D12 |
| B | D13 |
| C | D7 |
| D | D6 |
| E | D5 |
| F | D11 |
| G | D8 |
| DP | D4 |

Connect common cathode to GND and use a resistor in series with each segment (e.g. 330 Ω, verify current against component ratings).

| Keypad header | Arduino |
|---|---|
| C4 | A5 |
| C3 | A4 |
| C2 | A3 |
| C1 | A2 |
| R1 | A0 |
| R2 | A1 |
| R3 | D2 |
| R4 | D3 |

D0/D1 are reserved for serial. Disconnect power before rewiring. Verify the physical display pinout against the exact part; the table specifies logical segments, not package pin numbers. Circuit photograph and full breadboard layout are pending.

## Implementation notes

![Actual prototype](images/hardware.webp)

The firmware drives segment pins HIGH to illuminate them, consistent with a common-cathode display. Use current-limiting resistors for individual segments. Verify the physical display pinout before wiring; the source specifies Arduino pins, not physical package pin numbers. The keypad uses column pull-ups and active-low row scanning.
