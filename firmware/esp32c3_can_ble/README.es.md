# Firmware GMLAN USB 1.0.1

[English](README.md)

Firmware de **solo escucha** para el ESP32-C3 SuperMini. Recibe HS-CAN, MS-CAN y
SW-CAN a la vez y envía las tramas por USB o, si no hay ningún programa leyendo
el USB, por Bluetooth LE. Los mismos pines sirven para la PCB GMLAN USB y para el
[montaje con módulos](../../DIY/README.es.md).

> **Pruebas realizadas:** el 1 de diciembre de 2026, el autor informó de que los
> tres buses funcionaban en un Opel Astra H con el montaje de módulos. Para
> publicar el `.bin`, se volvió a compilar el mismo código sin rutas locales del
> ordenador. **Ese archivo concreto no se ha probado en la placa, y el firmware
> aún no se ha probado en la PCB.**

## Pines

| Señal | GPIO |
| --- | ---: |
| SPI `SCK` / `MOSI` / `MISO` | 6 / 7 / 5 |
| HS-CAN `CS` / `INT` | 10 / 3 |
| MS-CAN `CS` / `INT` | **1** / 20 |
| SW-CAN, recepción (TWAI) | 0 |
| SW-CAN, transmisión (TWAI), sin usar | 4 |

| Bus | Controlador | Velocidad |
| --- | --- | ---: |
| HS-CAN | MCP2515 (8 MHz) | 500 kbit/s |
| MS-CAN | MCP2515 (8 MHz) | 95,238 kbit/s |
| SW-CAN | TWAI del ESP32-C3 | 33,333 kbit/s |

Las velocidades son las del Astra H de pruebas. Cambia el código si tu coche usa
otras.

## Seguridad y privacidad

- Los tres controladores están en modo de solo escucha, y el código no envía
  tramas CAN. En la PCB, los puentes JP1–JP3 vienen cerrados: quítalos si también
  quieres desconectar la transmisión por hardware.
- **El Bluetooth no requiere emparejamiento ni cifra los datos.** Si ningún
  programa tiene abierto el USB, alguien cercano podría conectarse y leer los
  datos del coche. No permite enviar órdenes al coche ni actualizar el firmware.
- El firmware se puede actualizar por USB. El SHA-256 detecta archivos dañados,
  pero **no demuestra quién los ha creado**. Descárgalos solo de este repositorio.

## Primera instalación

Haz la primera carga desde el código, con los buses desconectados. El `.bin` de
la release contiene **solo la aplicación**: no sirve por sí solo para una placa
nueva y **no se debe grabar en la dirección `0x0`**.

1. En Arduino IDE, instala **esp32 by Espressif Systems 3.3.11** y **mcp_can
   1.5.1** (Cory J. Fowler).
2. Abre `esp32c3_can_ble.ino`. Elige **ESP32C3 Dev Module**, activa **USB CDC On
   Boot** y selecciona el puerto de la placa.
3. Sube el programa. Si no aparece el puerto, conecta el USB mientras mantienes
   pulsado `BOOT`.

También puedes usar Arduino CLI desde la carpeta principal del repositorio. Cambia
`COM3` por tu puerto:

```text
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/esp32c3_can_ble
arduino-cli upload -p COM3 --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/esp32c3_can_ble
```

## Actualización

Usa `esp32c3_can_ble.ino.bin` para actualizar una placa compatible desde
[Astra H Launcher](https://github.com/Koretion/Astra-H-Launcher). Detén el coche
antes de actualizar y no desconectes el USB hasta que termine.

SHA-256 del archivo publicado:

```text
393579990178d85c5b1c89598fb78d865406a8b2f3a2720e26a7d450ca73fdc8
```

El launcher compara el número de versión, no el contenido. Si una placa ya tiene
otra compilación 1.0.1, **no ofrecerá esta como actualización**.

## Comunicación

- **USB CDC:** registros binarios con cabecera `A5 5A`, tipo, longitud de 16 bits,
  datos y CRC16-CCITT. Los números se envían en little-endian. Cada segundo también
  se envía el estado de los tres buses.
- **Bluetooth LE:** se anuncia como `TS10-CAN-C3`. El USB siempre tiene prioridad.
  Si hay demasiados datos para el Bluetooth, solo se envían las señales conocidas.
- El firmware mantiene en la RAM el último estado de algunas señales. El programa
  puede pedirlo por USB con `TS10_STATE` seguido de un salto de línea. Esos datos
  se pierden al apagar la placa.

El formato exacto está en `usbRecord()`, `sendStats()` y las funciones cercanas de
[`esp32c3_can_ble.ino`](esp32c3_can_ble.ino).

## Licencia

Copyright © 2026 Koretion. El código de esta carpeta tiene licencia
**GPL-3.0-or-later**. Las bibliotecas conservan sus propias licencias. Consulta
[LICENSES.md](../../LICENSES.md).
