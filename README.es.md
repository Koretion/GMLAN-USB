# GMLAN USB

[English](README.md) · **Español**

[![License](https://img.shields.io/badge/license-CERN--OHL--S--2.0%20%C2%B7%20GPL--3.0%20%C2%B7%20CC--BY--SA--4.0-blue.svg)](LICENSES.md)
[![Status](https://img.shields.io/badge/estado-prototipo%2C%20pendiente%20de%20validar-orange.svg)](HARDWARE_VERIFICATION_ES.md)
[![MCU](https://img.shields.io/badge/MCU-ESP32--C3%20SuperMini-E7352C.svg?logo=espressif&logoColor=white)](ESP32C3_ORIENTATION.md)
[![Buses](https://img.shields.io/badge/buses-HS--CAN%20%C2%B7%20MS--CAN%20%C2%B7%20SW--CAN-informational.svg)](#hardware-y-l%C3%ADmites)
[![KiCad](https://img.shields.io/badge/KiCad-10-314CB0.svg?logo=kicad&logoColor=white)](GMLAN_USB.kicad_pro)
[![Hackaday.io](https://img.shields.io/badge/Hackaday.io-p%C3%A1gina%20del%20proyecto-1A1A1A.svg?logo=hackaday&logoColor=white)](https://hackaday.io/project/207566-gmlan-usb-esp32-c3-cangmlan-interface)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-apoya%20el%20proyecto-FF5E5B.svg?logo=ko-fi&logoColor=white)](https://ko-fi.com/koretion)

Placa de expansión para **ESP32-C3 SuperMini** destinada a desarrollar una interfaz USB con tres conexiones de vehículo: **HS-CAN, MS-CAN y GMLAN de un solo hilo (SW-CAN)**.

Las comprobaciones CAD no sustituyen los ensayos del primer montaje, que siguen
pendientes. Las siete proximidades vía–pad de la auditoría del 22/10/2026 se
corrigieron el 23/10/2026 y están protegidas por una comprobación reproducible
de 0,20 mm.

**Estado: paquete de prototipo preparado; pendiente de validar el primer
ensamblado.** La orientación y el pinout de J1 están confirmados para el
ESP32-C3 SuperMini mostrado: cara de componentes visible, pines hacia abajo,
USB-C a la izquierda y jumpers TX a la derecha. En esa posición, la fila
superior empieza por `5V, GND, 3V3`, coincidiendo con la placa. Incluye
[firmware de solo escucha](firmware/esp32c3_can_ble/README.es.md), compatible con
[Astra H Launcher](https://github.com/Koretion/Astra-H-Launcher). Su código se ha
probado en un Opel Astra H con el [montaje de módulos](DIY/README.es.md), que usa los mismos
GPIO. **La PCB aún no se ha probado** en banco ni en un coche.

| J1 con USB-C a la izquierda | Pines de izquierda a derecha |
| --- | --- |
| Fila superior | `5V, GND, 3V3, GPIO4, GPIO3, GPIO2 (NC), GPIO1, GPIO0` |
| Fila inferior | `GPIO5, GPIO6, GPIO7, GPIO8 (NC), GPIO9 (NC), GPIO10, GPIO20, GPIO21 (NC)` |

La definición completa y bloqueada está en
[Orientación del ESP32-C3 SuperMini](ESP32C3_ORIENTATION.md).
La revisión pin a pin de los tres canales, sus componentes y los ensayos que
faltan está en [Verificación eléctrica del hardware](HARDWARE_VERIFICATION_ES.md).

## Vistas de la placa

![Render 3D de GMLAN USB con los componentes montados](GMLAN_USB_3D.png)

| Cara superior | Cara inferior |
| --- | --- |
| ![Cara superior de GMLAN USB](GMLAN_USB_Top.png) | ![Cara inferior de GMLAN USB](GMLAN_USB_Bottom.png) |

Renders generados con KiCad a partir del diseño, no fotografías de una unidad probada. Las vistas 3D de cara superior e inferior con componentes están en [GMLAN_USB_3D_Top.png](GMLAN_USB_3D_Top.png) y [GMLAN_USB_3D_Bottom.png](GMLAN_USB_3D_Bottom.png).

## Para qué sirve

Con firmware adecuado, permite desarrollar captura de tramas CAN, comunicación por USB con un ordenador o radio Android e integraciones con la electrónica del coche. Por ejemplo, investigar mensajes de mandos del volante, radio, pantallas o estados del vehículo, si esas señales están presentes en el bus y se conoce su codificación.

La integración con una radio como la TS10 requiere implementar el protocolo USB y la interpretación de mensajes. El repositorio no incluye esa integración, perfiles de vehículos ni bases de datos DBC. Fabricar la placa y conectar el ESP32 no proporciona por sí solo un adaptador de diagnosis listo para usar.

## Coches y compatibilidad

**No hay modelos confirmados con esta placa.** Depende de generación, año, equipamiento, cableado, capa física, velocidad y firmware. Las referencias externas permiten identificar candidatos para investigar:

| Modelo | Referencia disponible | Estado con GMLAN USB |
| --- | --- | --- |
| Opel/Vauxhall Vectra C | [arduino-gmlan](https://github.com/Afterglow/arduino-gmlan) documenta pruebas de SW-CAN con otro hardware; menciona un Vectra C de 2003 | Pendiente de adaptar y probar |
| Vauxhall VXR8 | El mismo proyecto documenta pruebas de GMLAN con otro hardware | Pendiente de adaptar y probar |
| Opel Astra H GTC | [MIKROE-4225](https://www.mikroe.com/single-wire-can-click), basado en NCV7356 | El firmware recibe los tres buses con el [montaje de módulos](DIY/README.es.md); **la PCB aún no se ha probado** |
| Otros Opel/Vauxhall o vehículos del grupo GM | La marca no identifica por sí sola la arquitectura de red | Sin confirmar; consultar el esquema de la variante concreta |

Los ejemplos enlazados no son firmware directamente instalable en esta placa. No se garantiza compatibilidad general con Chevrolet, Cadillac, Buick, GMC, Holden, Pontiac o Saab por pertenecer a una misma familia de fabricantes. Consulta los límites eléctricos y el procedimiento de comprobación en la [guía en español](README.es.md#compatibilidad-y-puesta-en-marcha).

## Contenido de la publicación

```text
.
├── README.md / README.es.md
├── LICENSE / LICENSES.md / LICENSES/
├── ESP32C3_ORIENTATION.md / HARDWARE_VERIFICATION_ES.md
├── GMLAN_USB_Top.png
├── GMLAN_USB_Bottom.png
├── GMLAN_USB_3D.png / GMLAN_USB_3D_Top.png / GMLAN_USB_3D_Bottom.png
├── GMLAN_USB.kicad_sch / GMLAN_USB.kicad_pcb / GMLAN_USB.kicad_pro
├── generate_pcba_files.py / generate_manufacturing.py
├── compare_schematic_pcb.py / update_symbol_pin_types.py
├── Manufacturing/  # Gerbers, taladros y especificación del pedido
├── Assembly/       # BOM, CPL e instrucciones de ensamblado
├── Enclosure/      # Caja M3, fuente Blender, generador y documentación
├── DIY/            # Montaje con módulos: manual, fotos y esquemas
├── firmware/       # Firmware de solo escucha para ESP32-C3
├── ORDERING_COSTS.md / ORDERING_COSTS.es.md
├── .gitattributes
└── .gitignore
```

- [Assembly](Assembly/README.es.md): pedido y ensamblado de la PCB.
- [Enclosure](Enclosure/README.es.md): fabricación de la caja.
- [Costes y problemas del pedido](ORDERING_COSTS.es.md): estimación del piloto, envío a España y aduanas.
- [Montaje económico con módulos](DIY/README.es.md): manual y esquemas para construirlo sin fabricar la PCB.
- [Firmware](firmware/esp32c3_can_ble/README.es.md): instalación, pines, comunicación y privacidad.

Los nombres canónicos de la caja son exclusivamente
`Enclosure/GMLAN_USB_base_M3.stl` y
`Enclosure/GMLAN_USB_lid_M3_insert.stl`. No se mantienen alias de modelos
anteriores. Las instrucciones vigentes de PCBA son los README de `Assembly/`;
no existen guías heredadas paralelas.

La publicación incluye los fuentes editables de KiCad y Blender, sus scripts de
generación, los entregables de fabricación, imágenes y documentación. Los
paquetes `.zip` se adjuntan a cada versión en Releases o se regeneran con
`generate_manufacturing.py`; `.gitignore` excluye además estado local, cachés y
copias de recuperación.

## Antes de fabricar

Encarga primero un lote corto de prueba y revisa la colocación de cada
componente en el visor PCBA del fabricante antes de pagar. Las pruebas físicas
del primer ensamblado siguen pendientes y deben superarse antes de cualquier
producción en serie.

- PCB de cuatro capas, **42,94 × 59,73 × 1,60 mm**, con 58 componentes en
  BOM/CPL, incluidos tres capuchones montados sobre JP1–JP3 (puentes cerrados).
- El ESP32-C3 SuperMini se aporta aparte y se inserta en P1/P2.
- **La entrada 5V requiere 5 V regulados; no conectarla a los 12 V del vehículo.**
  U6 eleva esos 5 V a `SW_VBAT` = 6,57 V nominales para U5. Antes de usar
  SW-CAN, comprueba 5 V en la entrada y aproximadamente 6,57 V en `SW_VBAT`
  bajo carga, además del rizado y la estabilidad.
- No hay terminaciones CAN de 120 Ω integradas. Verifica alimentación, cableado y terminación del montaje.
- Los informes locales DRC/ERC no registran infracciones con las exclusiones del proyecto; no sustituyen pruebas eléctricas ni validación en coche.
- Pendientes: pruebas de la primera PCB y del firmware en ella, y registro de compatibilidad por vehículo.
- **Licencias:** hardware CERN-OHL-S-2.0, firmware y scripts GPL-3.0-or-later y documentación
  CC-BY-SA-4.0. Detalle en [LICENSES.md](LICENSES.md).

## Hardware y límites

| Conexión | Hardware | Alcance |
| --- | --- | --- |
| HS-CAN, H/L | MCP2515 + TCAN3404-Q1 | CAN clásico diferencial |
| MS-CAN, H/L | Segundo MCP2515 + TCAN3404-Q1 | Segundo canal CAN clásico diferencial |
| SW-CAN, C/G | NCV7356 conectado al ESP32-C3 | SW-CAN/GMLAN de un hilo y masa; requiere control CAN en el ESP32 |
| USB-C | Conector del ESP32-C3 SuperMini | Protocolo de comunicación definido por el firmware |

Los MCP2515 llevan cristales de **8 MHz**: el firmware debe usar esa frecuencia. Aunque los transceptores TCAN3404 admiten CAN FD, los controladores MCP2515 son CAN clásico: **estos canales no admiten tramas CAN FD**. El rótulo MS-CAN tampoco garantiza compatibilidad con cualquier red de velocidad media: debe coincidir la capa física. No hay interfaces LIN, K-Line ni Ethernet de automoción.

Las salidas `INT` de ambos MCP2515 son open-drain. R13 y R14 proporcionan
pull-ups externos de 10 kΩ a 3,3 V en `HS_INT` y `MS_INT`, por lo que quedan
definidas desde el encendido sin depender de los pull-ups internos del ESP32-C3.

U3 y U4 llevan `SHDN` y `STB` conectados a GND para fijar el modo normal sin
depender de las polarizaciones internas débiles. U5 es exactamente el
`NCV7356D1R2G` en SOIC-8: `VBAT` (pin 5) recibe 6,57 V nominales desde U6 y `MODE0`/`MODE1`
(pines 2 y 3) reciben 3,3 V, por lo que queda fijado el modo normal. No se
implementan la alimentación directa desde la batería ni el modo de despertar
de alta tensión. La resistencia entre `LOAD` y `CANH`
es de 6,49 kΩ nominales (`R8 = 5,49 kΩ` y `R9 = 1 kΩ`), como especifica
onsemi. Al retirar `JP3`, `TxD` queda sin excitación externa, pero el propio
NCV7356 lo lleva al estado recesivo mediante su fuente de pull-up interna en
modo normal; no hace falta otra resistencia de pull-up. El módulo comercial
MIKROE-4225 emplea
el mismo `NCV7356D1R2G`; lo
he probado correctamente más de 20 veces en mi Opel Astra H GTC. Esa
experiencia valida el transceptor y el enlace SW-CAN en ese vehículo, pero no
sustituye la validación del primer ensamblado de esta PCB.

Referencias: [Microchip MCP2515](https://www.microchip.com/en-us/product/mcp2515), [TI TCAN3404-Q1](https://www.ti.com/product/TCAN3404-Q1) y [onsemi NCV7356](https://www.onsemi.com/pdf/datasheet/ncv7356-d.pdf).

## Compatibilidad y puesta en marcha

1. Identifica en la documentación técnica del coche el bus, su capa física, velocidad y punto de conexión. No se proporciona un pinout OBD universal; puede ser necesario acceder al conector de la radio u otro punto del mazo.
2. Fabrica y ensambla siguiendo [Assembly](Assembly/README.es.md).
3. Inserta el ESP32-C3 SuperMini en P1/P2 e instala el [firmware](firmware/esp32c3_can_ble/README.es.md). Comprueba que las velocidades coinciden con las de tu coche y usa Astra H Launcher u otro programa compatible.
4. Prepara alimentación regulada de 5 V, masa común y cableado específico. En banco debes proporcionar la terminación adecuada.
5. La fabricación entrega JP1/JP2/JP3 cerrados con los tres capuchones instalados, por lo que la transmisión queda habilitada en HS/MS/SW. Retirar un puente fuerza escucha pasiva en el bus correspondiente.
6. Registra modelo, año, motorización/equipamiento, bus, velocidad, punto de conexión, versión del firmware y funciones probadas.

Recibir tramas correctamente no demuestra por sí solo que funcionen diagnosis, radio o mandos del volante. Los informes locales de KiCad 10 del 14 de noviembre de 2026 comprueban reglas de diseño con exclusiones configuradas, no el funcionamiento físico ni la compatibilidad del software.

## Proyectos relacionados

- [Astra H Launcher](https://github.com/Koretion/Astra-H-Launcher): launcher Android para radios de coche, probado en una TS10 en un Opel
  Astra H. Usa esta placa como fuente de datos del vehículo recomendada, leyendo HS-CAN, MS-CAN y
  SW-CAN solo en escucha. Los proyectos se complementan sin depender uno del otro: la placa puede
  usarse con otro software y el launcher también funciona sin ella.

## Apoya el proyecto

GMLAN USB es gratuito y lo desarrollo en mi tiempo libre. Si te resulta útil y quieres
ayudar a que siga creciendo, puedes invitarme a un café en Ko-fi:

[![Apóyame en Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/koretion)
