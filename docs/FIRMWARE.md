# Arduino firmware

Source: [`src/main.cpp`](../src/main.cpp). `setup()` initializes serial at 9600 baud, sensor pins, display outputs and keypad column pull-ups. `loop()` drains incoming display commands, updates the keypad, then updates the sensor.

| Function | Behavior |
|---|---|
| `atualizarSensor` | Nominal 60 ms interval; 2 µs low, 10 µs trigger, echo timeout 30 ms |
| `lerTeclado` | Drives one row low, waits 10 µs, scans four columns; returns first pressed key |
| `atualizarTeclado` | Nominal 3 ms scan, 25 ms debounce, 2000 ms long press |
| `emitirBotao` | Sends BTN or LONG line |
| `mostrarNota` | Maps ASCII to segment masks and decimal point |
| `suportaToqueLongo` | True only for keys 12 and 16 |

Short presses on S12/S16 are emitted upon release; long presses are emitted once while held. Other keys emit on stable press. The scan returns the first active key; simultaneous chords are not supported. `pulseIn` can block up to 30 ms, so the scan interval is a target, not a guaranteed deadline. The firmware uses unsigned elapsed-time subtraction for scheduling.

See [hardware](HARDWARE.md) and [protocol](COMMUNICATION.md).
