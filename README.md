# GMLAN USB

[Documentación en español](README_ES.md) | [English documentation](README_EN.md)

Placa de expansión para **ESP32-C3 SuperMini** destinada a desarrollar una interfaz USB con tres conexiones de vehículo: **HS-CAN, MS-CAN y GMLAN de un solo hilo (SW-CAN)**.

**Estado: paquete de prototipo preparado; pendiente de validar el primer
ensamblado.** La orientación y el pinout de J1 están confirmados para el
ESP32-C3 SuperMini mostrado: cara de componentes visible, pines hacia abajo,
USB-C a la izquierda y jumpers TX a la derecha. En esa posición, la fila
superior empieza por `5V, GND, 3V3`, coincidiendo con la placa. No incluye
firmware ni aplicación USB. No hay pruebas documentadas de esta placa en coches
concretos; requiere desarrollo y validación antes de utilizarla como interfaz
funcional.

| J1 con USB-C a la izquierda | Pines de izquierda a derecha |
| --- | --- |
| Fila superior | `5V, GND, 3V3, GPIO4, GPIO3, GPIO2 (NC), GPIO1, GPIO0` |
| Fila inferior | `GPIO5, GPIO6, GPIO7, GPIO8 (NC), GPIO9 (NC), GPIO10, GPIO20, GPIO21 (NC)` |

La definición completa y bloqueada está en
[Orientación del ESP32-C3 SuperMini](ESP32C3_ORIENTATION.md).

## Vistas de la placa

| Cara superior | Cara inferior |
| --- | --- |
| ![Cara superior de GMLAN USB](GMLAN_USB_Top.png) | ![Cara inferior de GMLAN USB](GMLAN_USB_Bottom.png) |

Renders del diseño sin componentes montados, no fotografías de una unidad probada.

## Para qué sirve

Con firmware adecuado, permite desarrollar captura de tramas CAN, comunicación por USB con un ordenador o radio Android e integraciones con la electrónica del coche. Por ejemplo, investigar mensajes de mandos del volante, radio, pantallas o estados del vehículo, si esas señales están presentes en el bus y se conoce su codificación.

La integración con una radio como la TS10 requiere implementar el protocolo USB y la interpretación de mensajes. El repositorio no incluye esa integración, perfiles de vehículos ni bases de datos DBC. Fabricar la placa y conectar el ESP32 no proporciona por sí solo un adaptador de diagnosis listo para usar.

## Coches y compatibilidad

**No hay modelos confirmados con esta placa.** Depende de generación, año, equipamiento, cableado, capa física, velocidad y firmware. Las referencias externas permiten identificar candidatos para investigar:

| Modelo | Referencia disponible | Estado con GMLAN USB |
| --- | --- | --- |
| Opel/Vauxhall Vectra C | [arduino-gmlan](https://github.com/Afterglow/arduino-gmlan) documenta pruebas de SW-CAN con otro hardware; menciona un Vectra C de 2003 | Pendiente de adaptar y probar |
| Vauxhall VXR8 | El mismo proyecto documenta pruebas de GMLAN con otro hardware | Pendiente de adaptar y probar |
| Opel Astra H GTC | [MIKROE-4225](https://www.mikroe.com/single-wire-can-click), basado en NCV7356 | Probado por el autor más de 20 veces con funcionamiento correcto; valida el transceptor y ese caso de uso, no todavía esta PCB completa |
| Otros Opel/Vauxhall o vehículos del grupo GM | La marca no identifica por sí sola la arquitectura de red | Sin confirmar; consultar el esquema de la variante concreta |

Los ejemplos enlazados no son firmware directamente instalable en esta placa. No se garantiza compatibilidad general con Chevrolet, Cadillac, Buick, GMC, Holden, Pontiac o Saab por pertenecer a una misma familia de fabricantes. Consulta los límites eléctricos y el procedimiento de comprobación en la [guía en español](README_ES.md#compatibilidad-y-puesta-en-marcha).

## Contenido de la publicación

```text
.
├── README.md / README_ES.md / README_EN.md
├── LICENSE / LICENSES.md / LICENSES/
├── ESP32C3_ORIENTATION.md
├── HARDWARE_VERIFICATION_ES.md
├── GMLAN_USB_Top.png
├── GMLAN_USB_Bottom.png
├── GMLAN_USB.kicad_sch / GMLAN_USB.kicad_pcb / GMLAN_USB.kicad_pro
├── generate_pcba_files.py / generate_manufacturing.py
├── compare_schematic_pcb.py / update_symbol_pin_types.py
├── Manufacturing/  # Gerbers, taladros y especificación del pedido
├── Assembly/       # BOM, CPL e instrucciones de ensamblado
├── Enclosure/      # Caja M3, fuente Blender, generador y documentación
├── .gitattributes
└── .gitignore
```

- [Assembly](Assembly/README_ES.md): pedido y ensamblado de la PCB.
- [Enclosure](Enclosure/README_ES.md): fabricación de la caja.
- [Verificación eléctrica](HARDWARE_VERIFICATION_ES.md): contraste pin a pin
  con los fabricantes, límites y plan de validación del primer ensamblado.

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

- PCB de cuatro capas, **42,94 × 59,73 × 1,60 mm**, con 58 componentes en
  BOM/CPL, incluidos tres capuchones montados sobre JP1–JP3 (puentes cerrados).
- El ESP32-C3 SuperMini se aporta aparte y se inserta en P1/P2.
- **La entrada 5V requiere 5 V regulados; no conectarla a los 12 V del vehículo.**
  U6 eleva esos 5 V a `SW_VBAT` = 6,57 V nominales para U5. Antes de usar
  SW-CAN, comprueba 5 V en la entrada y aproximadamente 6,57 V en `SW_VBAT`
  bajo carga, además del rizado y la estabilidad.
- No hay terminaciones CAN de 120 Ω integradas. Verifica alimentación, cableado y terminación del montaje.
- Los informes locales DRC/ERC no registran infracciones con las exclusiones del proyecto; no sustituyen pruebas eléctricas ni validación en coche.
- Pendientes: firmware, pruebas del primer ensamblado y registro de compatibilidad por vehículo.
- **Licencias:** hardware CERN-OHL-S-2.0, scripts GPL-3.0-or-later y documentación
  CC-BY-SA-4.0. Detalle en [LICENSES.md](LICENSES.md).
