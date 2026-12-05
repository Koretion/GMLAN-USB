# Montaje económico con módulos

[English](README.md)

Este manual explica cómo montar un receptor de HS-CAN, MS-CAN y SW-CAN con
módulos comprados por internet, sin fabricar la PCB GMLAN USB. Está basado en el
prototipo usado para escuchar los tres buses de un Opel Astra H.

**Estado a 1 de diciembre de 2026:** llevo más de dos meses usando el
prototipo instalado en mi Astra H, alimentado a 5 V desde un USB de la radio TS10
y en modo de solo escucha, sin ningún problema. Tras pasar `CS` de MS-CAN a GPIO1
e instalar el firmware común, he comprobado en el coche que los tres buses
funcionan.

> **Montaje experimental y de solo escucha.** Hay que desoldar componentes SMD.
> Una conexión incorrecta puede dañar los módulos, el USB o el coche. No lo uses
> para transmitir ni lo conectes a otro coche sin comprobar antes sus buses.

![Prototipo dentro de su caja, con el USB y los conectores de los tres buses](images/prototype.jpg)

*Prototipo en su caja. Los colores de los cables no siguen un código.*

![Interior del prototipo el 1 de diciembre de 2026](images/prototype_open.jpg)

> **Usa los esquemas, no la foto, para hacer las conexiones.** La foto muestra el
> prototipo con `CS` de MS-CAN en GPIO1 y `TX`/`RX` del MIKROE ya corregidos, pero
> no permite seguir todos los cables. Las resistencias añadidas no se ven porque
> están cubiertas con termorretráctil.

## Materiales

| Cantidad | Pieza | Comprobar antes de comprar |
| ---: | --- | --- |
| 1 | ESP32-C3 SuperMini | 16 pines, USB-C y pines GPIO0, 1, 3, 5, 6, 7, 10 y 20 |
| 2 | Módulo MCP2515 + TJA1050 | Cristal de **8 MHz** y una distribución como la del esquema 1 |
| 2 | Módulo SN65HVD230 (VP230) | Pines `3.3V`, `GND`, `RX` y `TX` |
| 1 | MIKROE-4225 Single Wire CAN Click | Chip NCV7356D1R2G |
| 3 | Resistencia de 10 kΩ | Una para el `TX` de cada SN65HVD230 y otra para el `RX` del MIKROE |

También necesitas cables finos, cable CAT6 flexible, tubo termorretráctil, un
cable USB-C de datos, un conector para los buses y una caja no conductora. Para soldar hacen falta un
soldador de punta fina, flux, malla de desoldar, cinta Kapton y un multímetro.
El aire caliente facilita mucho la retirada de `U1`.

El MIKROE-4225 suele encontrarse en distribuidores de electrónica. Compara el
precio total con envío e impuestos. En los módulos genéricos, fíate de los chips
y de las mediciones, no solo de la foto del anuncio: **pueden llegar versiones
distintas**.

### Precio orientativo

Precios de los anuncios consultados el 30 de noviembre de 2026, para montar una
unidad:

| Pieza | Cantidad | Precio por unidad | Total |
| --- | ---: | ---: | ---: |
| MCP2515 + TJA1050 (AliExpress) | 2 | 2,50 € | 5,00 € |
| SN65HVD230 (AliExpress) | 2 | 2,42 € | 4,84 € |
| ESP32-C3 SuperMini con pines soldados (AliExpress, en oferta) | 1 | 3,40 € | 3,40 € |
| **Total en AliExpress** | | | **13,24 €** |
| MIKROE-4225 (tienda de MIKROE, en oferta) | 1 | 8,80 USD | **8,80 USD** |

Los precios de AliExpress incluyen el IVA, pero los aranceles se calculan al
pagar. **Faltan los gastos de envío y los posibles aranceles.** El precio de
MIKROE está en dólares, y en el anuncio no se ve si incluye impuestos. Tampoco se
incluyen las resistencias de 10 kΩ, los cables, el conector OBD, la caja ni las
herramientas.

Sin las ofertas, el ESP32-C3 costaba 4,58 € (el precio más bajo de los 30 días
anteriores) y el MIKROE-4225, 11,00 USD. El total sería de **14,42 € + 11,00 USD**,
con los mismos gastos aparte. Para comparar, consulta los
[costes de la PCB](../ORDERING_COSTS.es.md).

## 1. Preparar los dos MCP2515

![Retirada del TJA1050 y puntos de soldadura del MCP2515](images/1_mcp2515_es.svg)

El MCP2515 funciona a 3,3 V, pero el TJA1050 necesita 5 V. Por eso se retira el
TJA1050 y se usa el SN65HVD230. **Repite estos pasos en los dos módulos:**

1. Comprueba que el cristal indica `8.000`.
2. Protege las piezas cercanas con cinta Kapton y aplica flux en `U1`.
3. Calienta todas las patillas de `U1` a la vez y retíralo sin hacer fuerza. Sin
   aire caliente, puedes cortar con cuidado las patillas y desoldarlas una a una.
4. Limpia los pads y comprueba que no haya cortocircuitos entre ellos.
5. Comprueba la continuidad entre estos puntos:
   - pad 1 de `U1` y pin 1 del MCP2515 (`TXCAN`);
   - pad 4 de `U1` y pin 2 del MCP2515 (`RXCAN`).
6. Suelda un cable fino **solo al pad 4** y fíjalo para que no pueda arrancarlo.
   Deja el **pad 1 (`TXCAN`) sin conectar**: así el MCP2515 no puede transmitir
   al coche.
7. Deja `J1` sin puente. No uses las bornas ni `J3` de este módulo.

La muesca dibujada junto a `U1` marca el lado de los pines 1 y 8. **Si la
continuidad no coincide, no sigas:** tu módulo tiene otra distribución.

## 2. Preparar los dos SN65HVD230

![Resistencia que se retira del SN65HVD230](images/2_sn65hvd230_es.svg)

Repite estos pasos en los dos módulos:

1. Sin alimentación y sin conectar al coche, mide la resistencia entre `CANH` y
   `CANL`. Si está instalada la terminación, marcará unos 120 Ω.
2. Retira la resistencia `121` (o `120R`) conectada entre `CANH` y `CANL`.
3. Conserva la resistencia `103`. Comprueba que una los pines 8 (`Rs`) y `GND`
   del chip. Según TI, 10 kΩ en ese punto activan el modo con control de flanco.
4. Vuelve a medir: ya no deben aparecer 120 Ω, sino un valor mucho mayor.
5. No pongas ningún puente entre `CANH` y `CANL`.

Haz estas conexiones en cada pareja de módulos. **Solo se usa la recepción:**

| SN65HVD230 | Pin del chip | Conexión |
| --- | --- | --- |
| `RX` | 4 (`R`) | Pad 4 de `U1` (`RXCAN`) de su MCP2515 |
| `TX` | 1 (`D`) | 3V3 a través de una resistencia de **10 kΩ** |

La resistencia mantiene `TX` en nivel alto (estado recesivo) para que no quede al
aire. No unas `TX` al pad 1 de `U1`. Usa una resistencia para cada módulo.

Antes de soldar, comprueba que `TX` y `RX` tienen continuidad con los pines 1 y
4 del chip. Aísla la parte inferior del SN65HVD230 si lo fijas sobre el MCP2515.

## 3. Preparar el MIKROE-4225

![Selector VCC SEL y conexiones del MIKROE-4225](images/3_mikroe_4225_es.svg)

> **Este cambio es imprescindible.** De fábrica, `VCC SEL` viene en 5 V. Esa
> tensión puede llegar al pin `TX` a través de la resistencia pull-up y dañar
> GPIO0.

![MIKROE-4225 de fábrica: resistencia de 0 Ω en el lado de 5V de VCC SEL](images/vcc_sel_stock.jpg)

*Placa de fábrica: la resistencia marcada «0» une el pad central con el de 5V.*

![Cambio en VCC SEL: quitar la resistencia del lado de 5V y unir con estaño el lado de 3V3](images/vcc_sel_change.jpg)

*En rojo, la resistencia que hay que quitar. En verde, dónde va la unión de estaño: entre el pad de 3V3 y el central.*

1. Retira la resistencia de 0 Ω que une el pad central de `VCC SEL` con el de 5V.
   Después, **une con estaño el pad central y el de 3V3**, como en el prototipo.
   También puedes soldar ahí la resistencia de 0 Ω. Si tu placa ya viene en 3V3,
   no cambies nada.

   ![VCC SEL con estaño en el lado de 3V3 y el lado de 5V libre](images/vcc_sel.jpg)

   *Prototipo: la unión de estaño está en el lado de 3V3 (foto girada y enfocada por software).*

2. Comprueba que el pad central tiene continuidad con el pin `3V3` y no con `5V`.
   **Nunca unas los tres pads:** conectarías 5 V con 3,3 V y podrías dañar el
   ESP32-C3 y los demás módulos.
3. Comprueba la continuidad de `TX` con el pin 4 del NCV7356 y de `RX` con el
   pin 1. Los nombres pueden confundir: **`TX` es la salida del módulo hacia el
   ESP32-C3**.
4. Haz estas conexiones:

| MIKROE-4225 | Conexión |
| --- | --- |
| `TX` | GPIO0, después de comprobar la tensión (apartado 5) |
| `RX` | 3V3 a través de una resistencia de **10 kΩ**; **no lo conectes a GPIO4** |
| `MD0` y `MD1` | 3V3 |
| `3V3` | 3V3 |
| `GND` | GND |
| `VIN` | Pin `5V` del ESP32-C3 |
| Borna `CANH` | SW-CAN |
| Pin lateral `5V` | Sin conectar; comparte la red con `VIN` |

> **Error que ya se cometió: confundir `TX` y `RX`.** En el primer montaje, `TX`
> estaba fijado a 3,3 V y `RX` iba a GPIO4. **No se recibía SW-CAN.** El 19 de
> septiembre se corrigió en el firmware y en las instrucciones: `TX` va a **GPIO0** y `RX`, a
> **3,3 V** con 10 kΩ. Los rótulos indican la función del módulo: `TX` envía datos al
> ESP32-C3 y `RX` los recibe. Los pines del chip se llaman al revés:
>
> | Pin del MIKROE | Pin del NCV7356 | Función | Conexión |
> | --- | --- | --- | --- |
> | `TX` | 4 (`RxD`) | Datos recibidos del coche | **GPIO0** |
> | `RX` | 1 (`TxD`) | Datos que se enviarían al coche | **3V3 con 10 kΩ** |

En mi prototipo medí **9,95 kΩ entre `RX` y 3V3**, lo esperado con una resistencia de 10 kΩ. No
dejes ningún otro cable unido a `RX`.

**Alimentar `VIN` a 5 V ha funcionado sin problemas en el prototipo**, que lleva
más de dos meses instalado en el Astra H. Según onsemi, el NCV7356 está
plenamente especificado por encima de 6 V; entre 5 y 6 V indica un nivel de
transmisión más bajo, pero este montaje no transmite. Aun así, la prueba
corresponde a una sola unidad y un solo coche. El corte por baja tensión puede
producirse hasta con 4,8 V: si mides menos de 5 V, revisa el USB y los cables.

## 4. Conectar todos los módulos

![Esquema completo de conexiones](images/4_wiring_es.svg)

| ESP32-C3 | MCP2515 HS-CAN | MCP2515 MS-CAN | Otros módulos |
| --- | --- | --- | --- |
| GPIO6 | `SCK` | `SCK` | — |
| GPIO7 | `SI` | `SI` | — |
| GPIO5 | `SO` | `SO` | — |
| GPIO10 | `CS` | — | — |
| GPIO3 | `INT` | — | — |
| GPIO1 | — | `CS` | — |
| GPIO20 | — | `INT` | — |
| GPIO0 | — | — | `TX` del MIKROE |
| GPIO4 | — | — | **Sin conectar** |
| 3V3 | `VCC` | `VCC` | `3.3V` de los dos SN65HVD230 y, con 10 kΩ para cada uno, sus pines `TX`; `3V3`, `MD0` y `MD1` del MIKROE y, con otra de 10 kΩ, su pin `RX` |
| 5V | — | — | Solo `VIN` del MIKROE |
| GND | `GND` | `GND` | `GND` de todos los módulos |

El firmware configura GPIO4 como transmisor de SW-CAN, pero ese pin queda sin
conectar. Haz cortos los cables SPI, aísla cada unión y sujeta los módulos para
que no se toquen.

![Fila del ESP32-C3 con GPIO5, 6, 7, 8, 9, 10, 20 y 21](images/esp32_pins.jpg)

*Fila de GPIO5 a GPIO21, con el USB a la izquierda: 5, 6, 7, 8, 9, 10, 20 y 21.
GPIO8, GPIO9 y GPIO21 están libres.*

### Compatibilidad con la PCB

**Los dos montajes usan los mismos GPIO de recepción y de SPI, por lo que pueden
usar el mismo firmware.** La PCB también conecta GPIO4 a la transmisión SW-CAN
mediante `JP3`; en este montaje, GPIO4 queda sin conectar.

## 5. Comprobar el montaje sin el coche

Con todo desconectado:

1. Comprueba que no hay cortocircuitos entre `3V3`, `5V` y `GND`.
2. Comprueba una a una las conexiones de la tabla anterior.
3. Comprueba que ya no hay 120 Ω entre `CANH` y `CANL` en ningún SN65HVD230.

Después, deja **el cable de `TX` del MIKROE desconectado de GPIO0** y alimenta el
montaje solo por USB-C:

4. Mide `3V3` en todos los módulos: debe estar entre 3,0 y 3,6 V. El `TX` de cada
   SN65HVD230 debe tener casi la misma tensión.
5. Mide `VIN` del MIKROE, que debe ser de unos 5 V, y la tensión entre su `TX` y
   `GND`, que **no debe superar la de `3V3`**. Si es mayor, no lo conectes y
   revisa `VCC SEL`.
6. Desconecta el USB, une `TX` a GPIO0 y vuelve a conectarlo.
7. Si algo se calienta o el USB se desconecta, corta la alimentación de inmediato.

## 6. Firmware

El firmware 1.0.1 ya usa esta configuración. Sigue la
[guía del firmware](../firmware/esp32c3_can_ble/README.es.md) para instalarlo:

| Bus | Controlador | Velocidad | Modo |
| --- | --- | ---: | --- |
| HS-CAN | MCP2515, cristal de 8 MHz | 500 kbit/s | Solo escucha |
| MS-CAN | MCP2515, cristal de 8 MHz | 95,238 kbit/s | Solo escucha |
| SW-CAN | TWAI del ESP32-C3 | 33,333 kbit/s | Solo escucha |

Estas velocidades corresponden al Astra H de pruebas. MS-CAN no funciona a
100 kbit/s: necesita una configuración específica. Carga el firmware con los
buses desconectados y con `USB CDC On Boot` activado.

Además del modo de solo escucha del firmware, **este cableado impide transmitir
en los tres buses**. En HS-CAN y MS-CAN, `TXCAN` queda sin conectar y el `TX` de
cada SN65HVD230 se mantiene a 3,3 V con 10 kΩ. En SW-CAN, el `RX` del MIKROE se
mantiene a 3,3 V con 10 kΩ y GPIO4 queda sin conectar. No cambies estas conexiones.

## 7. Conectar al Opel Astra H

Estos pines corresponden **solo al Astra H usado en las pruebas**. En otro coche,
consulta su documentación y comprueba los buses antes de conectar nada.

| Bus | Pin OBD | Conexión |
| --- | ---: | --- |
| HS-CAN H | 6 | `CANH` del SN65HVD230 de HS-CAN |
| HS-CAN L | 14 | `CANL` del SN65HVD230 de HS-CAN |
| MS-CAN H | 3 | `CANH` del SN65HVD230 de MS-CAN |
| MS-CAN L | 11 | `CANL` del SN65HVD230 de MS-CAN |
| SW-CAN | 1 | `CANH` del MIKROE-4225 |
| Masa | 4 y 5 | `GND` común |
| Batería, 12 V | 16 | **No conectar** |

### Cable hasta el OBD

Yo usé un cable **CAT6** entre el OBD, situado debajo del freno de mano, y
la guantera. El cable pasa por la zona de la palanca de cambios y sube por la
consola central. El prototipo está en la guantera, conectado a un USB de la TS10.

| Cable CAT6 | Pin OBD | Conexión |
| --- | ---: | --- |
| Blanco/Naranja | 6 | HS-CAN H |
| Naranja | 14 | HS-CAN L |
| Blanco/Verde | 3 | MS-CAN H |
| Verde | 11 | MS-CAN L |
| Blanco/Azul | 1 | SW-CAN |
| Azul | 5 | GND |
| Marrón | 4 | GND |
| Blanco/Marrón | 16 | **Sin conectar** |

- Mantén `H` y `L` de cada bus en el mismo par trenzado. Comprueba cada hilo con
  el multímetro, porque los colores pueden cambiar.
- Usa cable **flexible (multifilar)**: el rígido puede romperse con las
  vibraciones. Que sea lo más corto posible: funciona como una derivación del bus
  y, si es largo, puede causar errores, sobre todo en HS-CAN. No anoté la
  longitud del cable que instalé.
- Deja el hilo blanco/marrón **sin conectar en el OBD** y aísla sus dos extremos.
  Si lo unes al pin 16, llevará 12 V permanentes sin fusible.
- Sujeta el cable lejos de los mecanismos del freno de mano y de la palanca,
  de bordes cortantes y de los airbags y su cableado.
- En el lado del OBD usé [este conector](https://es.aliexpress.com/item/1005010414496070.html)
  para llevar el cable.

### Compartir el OBD y el USB

- Si usas un duplicador de OBD (yo uso [este](https://es.aliexpress.com/item/1005007095119325.html)) para conectar a la vez este montaje y un ELM327,
  ten en cuenta que el duplicador no lleva el MS-CAN (pines 3 y 11). Tendrías que
  sacarlo de los cables del CAN-Bus que van a la radio. Si todo va en el hueco de
  la guantera, no hay problema: así lo tengo yo.
- Uso un hub USB de 5 puertos para conectar todo a un mismo USB de la TS10. El hub
  admite alimentación externa de 5 V. Al apagar el coche se apaga la TS10 y deja
  de dar corriente a sus USB. Estoy valorando alimentar el hub con una power bank
  para que la dashcam siga funcionando más tiempo, pero **no lo he probado**:
  antes quiero estudiar los riesgos.

### Alimentación y primera conexión

El montaje se alimenta solo por USB-C; yo uso un USB de la TS10. No conectes los
12 V del OBD a `VIN`, `5V` ni `3V3`. Tampoco alimentes el pin `5V` con otra
fuente mientras esté conectado el USB.

1. Con el coche estacionado, apagado y con los buses en reposo, mide `CANH` y
   `CANL` en HS-CAN y MS-CAN. Cada pareja debe marcar unos 60 Ω.
2. Conecta el montaje sin alimentar y repite la medición. El valor no debe
   cambiar de forma apreciable. **Si baja a unos 40 Ω, queda una terminación de
   120 Ω en el montaje:** desconéctalo y revísalo.
3. No hagas esta medición en SW-CAN ni le añadas una resistencia de 120 Ω.
4. Prueba los buses de uno en uno, con el motor parado: primero HS-CAN, después
   MS-CAN y por último SW-CAN. Apaga el coche y desconecta el USB antes de cada
   cambio.
5. Si aparecen avisos en el cuadro o algo deja de funcionar, desconecta el
   montaje.

Usa derivaciones cortas, trenza cada pareja `CANH`/`CANL` y no cortes los cables
del coche. Este montaje **no incluye las protecciones de la PCB** contra descargas
y sobretensiones en los buses. El prototipo lleva más de dos meses instalado sin
problemas, pero eso no sustituye esas protecciones. Si lo dejas instalado, aísla y
sujeta bien los módulos y revísalos de vez en cuando.

## Si algo no funciona

| Problema | Qué comprobar |
| --- | --- |
| No arranca ningún MCP2515 | `3V3`, `GND`, `SCK`, `SI` y `SO` |
| Falla solo el MCP2515 de HS-CAN | `CS` en GPIO10 e `INT` en GPIO3 |
| Falla solo el MCP2515 de MS-CAN | `CS` en GPIO1, `INT` en GPIO20 y que el firmware use GPIO1 para `CS` |
| HS-CAN o MS-CAN arranca, pero no recibe | Cristal de 8 MHz, velocidad, `RX` al pad 4 de `U1`, `TX` a 3,3 V con 10 kΩ, `CANH`/`CANL` y masa común |
| SW-CAN no recibe | `TX` y `RX` del MIKROE intercambiados (apartado 3), `VIN`, `MD0` y `MD1` a 3,3 V, `TX` en GPIO0, masa común y velocidad |
| Aumentan los errores de un bus | Velocidad, masa, conexiones y longitud de los cables |
| La resistencia de HS-CAN o MS-CAN baja a unos 40 Ω | Resistencia `121`/`120R` sin retirar |

## Esquemas y fuentes

Los esquemas SVG se generan con `python DIY/generate_diagrams.py`.

- El cableado, las velocidades y los pines OBD proceden del prototipo y del
  firmware 1.0.1 usado para las pruebas.
- Tengo el prototipo instalado y funcionando en el coche. Para montarlo:
  - retiré `U1` de los dos MCP2515 y todas las resistencias de 120 Ω;
  - en `VCC SEL`, quité la resistencia de 5V y uní con estaño los pads de 3V3;
  - conecté `VIN` al pin `5V` del ESP32-C3, alimentado por un USB de la TS10;
  - usé cable CAT6 entre el OBD y la guantera.
- **Transmisión en HS-CAN y MS-CAN:** el 1 de diciembre comprobé los dos
  SN65HVD230 y todo estaba correcto: `TX` sin continuidad con el pin 1 del
  MCP2515, unos 10 kΩ entre `TX` y `3.3V`, y ninguna resistencia de 120 Ω entre
  `CANH` y `CANL`. No anoté los valores exactos.
- **SW-CAN:** en mi prototipo, `TX` del MIKROE va a GPIO0. `RX` va a 3V3 por una
  resistencia (**medí 9,95 kΩ**), no tiene continuidad con GND y no está
  conectado a ningún GPIO. De esa unión sale un cable que no uso; aislé su
  conector con termorretráctil. **No lo reproduzcas:** si tocara masa, el MIKROE
  podría transmitir en SW-CAN aunque el firmware esté en modo de solo escucha.
- Las capturas del 19 y 26 de septiembre, con la conexión de `TX` y `RX` ya
  corregida, confirmaron que se recibía SW-CAN.
- He sacado la distribución de los módulos de fotos del prototipo y de los
  productos. **Puede cambiar entre versiones**, por lo que hay que hacer todas
  las comprobaciones de continuidad. No he podido consultar el esquema oficial
  del MIKROE-4225 al preparar este manual.
- [SN65HVD230 (TI)](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf)
- [MCP2515 (Microchip)](https://www.microchip.com/en-us/product/mcp2515)
- [NCV7356 (onsemi)](https://www.onsemi.com/pdf/datasheet/ncv7356-d.pdf)
- [MIKROE-4225](https://www.mikroe.com/single-wire-can-click) y su
  [esquema](https://download.mikroe.com/documents/add-on-boards/click/single_wire_can_click/single-wire-can-click-schematic-v100.pdf)
- [Sustitución del TJA1050 por un SN65HVD230](https://linuxjedi.co.uk/making-a-can-bus-module-work-with-a-raspberry-pi/),
  un método alternativo que suelda el chip directamente en `U1`
