# Communication protocol

USB serial uses 9600 baud, default pySerial 8N1. The Arduino sends newline-terminated ASCII. The host sends single ASCII display commands without a newline.

| Direction | Example | Meaning |
|---|---|---|
| Arduino → host | `Distancia: 25.43 cm` | Distance in cm |
| Arduino → host | `Sem resposta` | Echo timeout |
| Arduino → host | `BTN:5` | Short key event |
| Arduino → host | `LONG:12` / `LONG:16` | Long key event |
| Host → Arduino | `A`…`G` | Natural note |
| Host → Arduino | `c d f g a` | Sharp note, decimal point on |
| Host → Arduino | `0`…`9` | Instrument or mode indication |
| Host → Arduino | `L R P T r S -` | Major, minor, pentatonic, diatonic, recording, saved, blank |

`leitura_serial` buffers bytes until a newline, retains the latest sensor line in each batch and queues button events. Long events become integers 112 and 116. Display updates are sent only when the character changes; temporary indications last 1.5 s and the mode menu can hold a permanent indication. Invalid distances reset the filter. A serial exception sets the shutdown event.

```mermaid
sequenceDiagram
 participant A as Arduino
 participant R as Serial thread
 participant U as UI
 participant C as Audio callback
 A->>R: Distancia: 25.43 cm
 R->>R: Filter and publish tuple
 C->>C: Predict, map, synthesize
 C->>R: Shared target note
 R->>A: ASCII note
 A->>R: LONG:16
 R->>U: Queue event 116
 U->>R: Persistent mode indication
 R->>A: Mode digit
```

In Docker, pySerial uses `socket://host.docker.internal:7000`. The Windows bridge relays raw bytes bidirectionally with TCP_NODELAY. It serves one client at a time and opens COM3 per connection. TCP is a byte stream, not a message transport; line buffering remains necessary. There is no authentication or encryption.
