# Orientación bloqueada del ESP32-C3 SuperMini

Este documento define la orientación mecánica y eléctrica de `J1`. Es un
contrato del diseño: no debe reinterpretarse ni modificarse sin actualizar a la
vez el PCB, el esquema, la caja, esta tabla y las comprobaciones automáticas de
fabricación.

## Vista de referencia

La referencia es siempre la **cara superior de la placa GMLAN USB**, tal como
aparece en `GMLAN_USB_Top.png`:

- los conectores HS-CAN, MS-CAN y SW-CAN están abajo;
- los jumpers `HS`, `MS` y `SW` están a la derecha;
- el ESP32-C3 SuperMini se ve por su cara de componentes;
- el módulo `J1` y los zócalos hembra `P1/P2` se instalan en la cara `TOP` de
  la placa portadora y no se instala ningún componente en `BOTTOM`;
- sus pines macho apuntan hacia abajo y entran en los zócalos hembra `P1/P2`;
- el conector USB-C apunta a la izquierda, hacia la abertura
  lateral de la caja;
- no se instala con la cara de componentes mirando hacia la PCB ni con el USB-C
  a la derecha.

## Pinout fijado

Con el USB-C a la izquierda, ambas filas se leen de izquierda a derecha:

| Fila física | Pad J1 | Pin del SuperMini | Red/función en GMLAN USB |
| --- | ---: | --- | --- |
| Superior (`P1`) | 1 | 5V | `5V` |
| Superior (`P1`) | 2 | GND | `GND` |
| Superior (`P1`) | 3 | 3V3 | `3V3` |
| Superior (`P1`) | 4 | GPIO4 | `SW_TX_ENABLE` |
| Superior (`P1`) | 5 | GPIO3 | `HS_INT` |
| Superior (`P1`) | 6 | GPIO2 | Sin conectar |
| Superior (`P1`) | 7 | GPIO1 | `MS_CS` |
| Superior (`P1`) | 8 | GPIO0 | `SW_RX` |
| Inferior (`P2`) | 9 | GPIO5 | `MISO` |
| Inferior (`P2`) | 10 | GPIO6 | `SCK` |
| Inferior (`P2`) | 11 | GPIO7 | `MOSI` |
| Inferior (`P2`) | 12 | GPIO8 | Sin conectar |
| Inferior (`P2`) | 13 | GPIO9 | Sin conectar |
| Inferior (`P2`) | 14 | GPIO10 | `HS_CS` |
| Inferior (`P2`) | 15 | GPIO20 | `MS_INT` |
| Inferior (`P2`) | 16 | GPIO21 | Sin conectar |

Resumen visual:

```text
                        BORDE SUPERIOR DE GMLAN USB
              P1:  5V GND 3V3  4   3   2   1   0

 USB-C  ←        [ ESP32-C3 SUPERMINI, COMPONENTES VISIBLES ]       → jumpers TX

              P2:   5   6   7   8   9  10  20  21
                        CONECTORES CAN EN LA PARTE INFERIOR
```

## Bloqueo automático

`generate_pcba_files.py` y `generate_manufacturing.py` verifican las posiciones
y redes de los 16 pads, además de exigir que `5V`, `GND` y `3V3` permanezcan
alineados y en ese orden sobre los tres primeros pines de la fila superior.
El generador no recoloca esos textos ni el resto de la serigrafía del usuario.
La generación de Gerbers y paquetes también falla si cambia cualquiera de las
posiciones o redes bloqueadas.

Antes de insertar el módulo físico basta una comprobación visual final: con el
USB-C a la izquierda, los tres primeros pines de la fila superior deben leerse
`5V`, `GND` y `3V3`.
