# Verificación eléctrica del hardware

Revisión documental del 18 de octubre de 2026. Este documento contrasta el
esquema, el PCB, la BOM y las redes de cada encapsulado con las hojas de datos
de los fabricantes. No utiliza «100 % verificado» como sinónimo de «pasa DRC»:
una característica solo se considera completamente validada cuando también se
ha medido en una placa ensamblada bajo las condiciones indicadas.

## Significado de los estados

- **Comprobado en diseño:** referencia, encapsulado, pinout, valor y conexión
  coinciden con la documentación del fabricante y con el PCB generado.
- **Condicionado por el sistema:** el circuito es correcto únicamente si la red
  del vehículo, la terminación, la alimentación y el firmware cumplen la
  condición indicada.
- **Pendiente de ensayo:** no puede garantizarse solamente con archivos CAD;
  requiere medir el primer ensamblado.

La generación de fabricación bloquea las redes y valores críticos descritos a
continuación. Si se cambia silenciosamente un pin, transceptor, cristal, TVS o
componente de polarización, `generate_manufacturing.py` termina con error.

## Cierre de las auditorías de diseño

A fecha de esta revisión están implementadas todas las correcciones detectadas
por las auditorías documentales y automáticas que pueden resolverse en los
archivos CAD:

- esquema y PCB coinciden en 54 referencias eléctricas, 36 redes con nombre y
  182 nodos;
- DRC informa 0 infracciones, 0 pads sin conectar y 0 errores de footprint;
- ERC informa 0 errores y 0 avisos;
- BOM y CPL contienen las mismas 58 referencias de montaje (55 de placa más
  los capuchones JPC1–JPC3), todas en `TOP`;
- `J1`, `P1` y `P2` están en `TOP`, con el USB-C de J1 orientado a la izquierda;
- el elevador completo `U6/L2/D4/C17/C18/C19/R11/R12` está en `TOP`, conectado
  desde `5V` y ajustado a 6,57 V nominales en `SW_VBAT`;
- el generador rechaza pistas duplicadas y la revisión final no encuentra
  segmentos coincidentes.

## Cierre de la auditoría de fabricación del 18 de octubre de 2026

- `C11` y `D4` usan huellas coherentes con sus MPN y hojas de datos.
- `U1–U6` y `D1–D4` incorporan marcadores de orientación; los offsets CPL
  especiales se mantienen en la tabla reproducible del generador.
- `MS_TX_ENABLE` conserva un solo recorrido y las masas locales del elevador
  no atraviesan el plano `3V3`.
- Los entregables registrados dieron DRC/ERC a cero y coincidencia completa
  esquema–PCB con las exclusiones configuradas en el proyecto KiCad.

Este cierre se refiere al diseño y a sus entregables. La validación del primer
ensamblado, la previsualización final del montador y las medidas indicadas al
final de este documento siguen siendo hitos físicos obligatorios, no defectos
CAD pendientes.

## Cierre de la auditoría del 18/10/2026

- Se corrigió el rectángulo local `F.Fab` de J1 a `(-11,26; -9,00)`–
  `(11,26; 9,00)`. Es un cambio documental que no altera pads, cobre ni
  taladros.
- Se añadieron R13 y R14, ambos de 10 kΩ, desde `HS_INT` y `MS_INT` a `3V3`.
  Las interrupciones open-drain quedan definidas desde el encendido sin
  depender de la activación temprana de pull-ups internos del ESP32-C3.
- Los nombres `HS-CAN`, `MS-CAN` y `SW-CAN` se desplazaron bajo los bornes y se
  fijaron a 1,00 mm de altura con trazo de 0,18 mm.
- La tapa mantiene grabado de 0,50 mm, amplía los nombres de canal y marca
  inequívocamente `H/L`, `H/L` y `CAN/GND` sobre sus tres aberturas.
- Se regeneraron Gerbers, Excellon, BOM, CPL, renders, STL y los tres paquetes
  ZIP. El cierre registra DRC/ERC a cero, coincidencia completa esquema–PCB y
  55 referencias idénticas en BOM/CPL.

## Alimentación y módulo ESP32-C3

**Comprobado en diseño:** la placa no recibe directamente los 12 V del vehículo.
J1 recibe `5V`, `GND` y `3V3` del ESP32-C3 SuperMini; los MCP2515 y TCAN3404-Q1
trabajan a 3,3 V. U6 eleva los 5 V a `SW_VBAT` = 6,57 V nominales para el
NCV7356. El divisor R11 = 866 kΩ y R12 = 200 kΩ fija ese valor mediante
`VOUT = 1,233 V × (1 + R11/R12)`; incluyendo los extremos de referencia de TI
y la tolerancia del 1 % de ambas resistencias, el límite teórico conservador es
6,29…6,88 V. C19 (10 pF C0G) está en paralelo con R11 como condensador
feed-forward recomendado por TI para aumentar la sobreexcitación del comparador
y reducir pulsos dobles y rizado. C11 (10 µF) y C12 (100 nF) desacoplan 3,3 V;
C17/C18 (10 µF) filtran la entrada/salida del elevador y C9 (100 nF) más C10
(1 µF) desacoplan U5.
16 redes de J1 están bloqueadas en [ESP32C3_ORIENTATION.md](ESP32C3_ORIENTATION.md).

La alimentación del elevador sí está conectada al módulo: parte del pad 1 de
J1 (`5V`, 48,43 × 39,76 mm), recorre `In1.Cu` hasta la vía de 5 V situada en
58,00 × 48,00 mm y desde allí se distribuye por TOP hacia L2, C17 y los pines
4/5 de U6. Por eso el primer tramo no aparece en el render exclusivo de TOP.

**Condicionado por el sistema:** `5V` significa la salida regulada del módulo,
nunca batería de 12 V. Deben medirse aproximadamente 6,57 V en `SW_VBAT` bajo carga y
comprobar su rizado y estabilidad antes de conectar el bus del vehículo.
El NCV7356 tiene un UVLO máximo de 4,8 V, pero su funcionamiento plenamente
caracterizado requiere más de 6,0 V. El límite teórico conservador de 6,29 V
deja 0,29 V sobre ese umbral, por lo que `SW_VBAT` debe verificarse bajo carga.

La salida `3V3` procede del regulador del SuperMini y su capacidad no está
normalizada entre clones. La validación debe incluir el peor caso con el
ESP32-C3 activo y ambos canales diferenciales en dominante; si 3,3 V cae fuera
de tolerancia o el regulador se calienta, debe emplearse un módulo con regulador
documentado o alimentar la placa con un regulador de 3,3 V dimensionado aparte.

## HS-CAN: U1 + U3

**Comprobado en diseño:** U1 es `MCP2515-E/ST`, TSSOP-20 y rango extendido
−40…+125 °C. Sus conexiones empleadas coinciden con el pinout de Microchip:
TXCAN 1, RXCAN 2, OSC2 8, OSC1 9, VSS 10, INT 13, SCK 14, SI 16, SO 17,
CS 18, RESET 19 y VDD 20. SPI se comparte con U2 y cada controlador tiene CS e
INT independientes. R1 mantiene CS alto; R3/C13 forman el reset de encendido y
C5 desacopla VDD. Los pines opcionales sin usar quedan sin conectar como permite
la hoja de datos.

`INT` es una salida open-drain. R13 y R14 añaden pull-ups externos de 10 kΩ a
3,3 V en `HS_INT` y `MS_INT`, de modo que ambas líneas quedan definidas desde
el encendido sin depender de `INPUT_PULLUP`. A 3,3 V el reloj SPI debe limitarse
a 5 MHz, de acuerdo con la
especificación del MCP2515 para alimentaciones inferiores a 4,5 V.

Y1 es `ECS-80-18-30Q-VY-TR`, 8 MHz, carga nominal 18 pF y AEC-Q200. C1/C2 son
27 pF C0G; con dos ramas iguales aportan 13,5 pF y dejan unos 4,5 pF para la
capacitancia parásita del encapsulado y el trazado. El arranque, la frecuencia
y el margen térmico quedan **pendientes de ensayo** sobre el primer montaje.

U3 es exactamente `TCAN3404DRQ1` SOIC-8: TXD 1, GND 2, VCC 3, RXD 4, SHDN 5,
CANL 6, CANH 7 y STB 8. VCC recibe 3,3 V; SHDN y STB están unidos a GND, que es
la conexión indicada por TI para funcionamiento normal permanente. C7 es el
desacoplo de 100 nF. JP1 interrumpe TXCAN; al abrirlo, R5 mantiene TXD del
transceptor en recesivo. D1 (`PESD2CANFD24L-TR`, AEC-Q101) protege CANH y CANL
contra GND y J3 entrega H/L sin invertirlos.

## Segundo canal diferencial rotulado MS-CAN: U2 + U4

**Comprobado en diseño:** es eléctricamente una segunda copia independiente del
canal anterior. U2, Y2, C3/C4, R2, R4, C6, R6, C14, JP2, U4, C8, D2 y J4 tienen
la misma topología y pinout, con CS e INT propios.

**Límite que no debe confundirse:** el `TCAN3404-Q1` cumple la capa física
**ISO 11898-2:2016 de CAN de alta velocidad**, aunque el firmware configure una
tasa de bits media o baja. Este conector solo es compatible con una red llamada
«MS-CAN» si esa red concreta también utiliza una capa física ISO 11898-2. No es
un transceptor ISO 11898-3 tolerante a fallos y no debe conectarse como si lo
fuera. La velocidad por sí sola no identifica la capa física.

Para el caso GMLAN de GM, la especificación de doble hilo `GMW3122` define su
capa física a partir de CAN de alta velocidad ISO 11898 e incluye la velocidad
MS de 95,238 kbit/s. Por tanto, el tipo de transceptor elegido es el apropiado
para ese MS-CAN de doble hilo. Con el cristal de 8 MHz, el MCP2515 puede obtener
95,238095 kbit/s exactamente usando `BRP=1` (divisor temporal total 4 por la
fórmula `TQ=2×(BRP+1)/FOSC`) y 21 tiempos cuánticos por bit;
el firmware debe permitir configurar manualmente esos segmentos y el punto de
muestreo. Esto no autoriza a usar el canal en cualquier bus denominado MS-CAN.

U1/U2 son controladores CAN 2.0B clásicos. Aunque U3/U4 admitan CAN FD, estos dos
canales no pueden transmitir ni recibir tramas CAN FD con el MCP2515.

## SW-CAN/GMLAN: U5

**Comprobado en diseño:** U5 es el código exacto `NCV7356D1R2G`, SOIC-8, no una
variante de 14 pines ni otro transceptor onsemi. El pinout bloqueado es:

| Pin | Función | Red de la placa |
| ---: | --- | --- |
| 1 | TxD | `SW_TXD`, a JP3 |
| 2 | MODE0 | `3V3` |
| 3 | MODE1 | `3V3` |
| 4 | RxD | `SW_RX`, pull-up R7 de 2,7 kΩ a 3,3 V |
| 5 | VBAT | `SW_VBAT` (6,57 V nominales) |
| 6 | LOAD | `NCV_LOAD` |
| 7 | CANH | `SW_CAN_PRE` |
| 8 | GND | `GND` |

MODE0=MODE1=alto selecciona modo normal. La aplicación de ocho pines publicada
por onsemi se reproduce mediante R8+R9 = 5,49 kΩ + 1 kΩ = 6,49 kΩ entre LOAD y
CANH; L1 = 47 µH con R10 = 1 kΩ en paralelo; C15 = 100 pF hacia `SW_VBAT`; C16 =
100 pF hacia GND; y D3 `SZNUP1105LT1G` junto al conector. J5 entrega `SW_CAN`
y GND. RxD requiere el pull-up externo R7 que aparece en el circuito de
aplicación. TxD incorpora en U5 una fuente pull-up de 10…50 µA, por lo que abrir
JP3 deja el transmisor en recesivo sin otra resistencia. Los tres puentes se
entregan cerrados, con los capuchones JPC1–JPC3 montados para que no se
pierdan; para arrancar en escucha pasiva se aparca cada capuchón en un solo pin.

**Condicionado por la alimentación:** onsemi especifica funcionamiento completo
con `VBAT` por encima de 6 V; entre 5,0 y 6,0 V clasifica la salida dominante
como funcionamiento de batería baja y da 3,4…5,1 V. Este diseño no implementa
entrada directa de batería, protección de alimentación ISO 7637 ni los modos
sleep/HVWU. Por ello el elevador se ajusta a 6,57 V nominales, pero el nivel
dominante, el rizado y la compatibilidad con el vehículo quedan pendientes de
medida en una placa ensamblada.

## Terminación, protección y conectores

- J3/J4 son conexiones diferenciales H/L; J5 es señal/masa. Los tres usan
  `JL124D-35002G01`, paso 3,5 mm, taladro 1,2 mm y pad 2,0 mm para patillas de
  0,8 × 0,5 mm.
- D1/D2 son TVS dobles de 24 V y baja capacidad destinados a CAN/CAN FD. D3 es
  la variante automotriz AEC-Q101 indicada por onsemi para CAN de un hilo/LIN.
- No hay resistencias de terminación de 120 Ω. Esto es intencionado para una
  interfaz que se conecta como nodo adicional a un bus ya terminado. En banco
  debe reproducirse la terminación correcta del bus ensayado.
- DRC/ERC y la comparación automática confirman continuidad lógica, reglas de
  fabricación y coincidencia esquema/PCB; no certifican inmunidad EMC, pulsos
  ISO 7637, ESD del producto completo ni compatibilidad con un vehículo.

## Coordenadas y orientación de montaje

**Comprobado en los archivos del proyecto:** el CPL no contiene coordenadas
copiadas manualmente. `Mid X`, `Mid Y`, cara y ángulo se exportan directamente
de la posición y orientación vigentes de cada footprint del PCB. La generación
exige que BOM y CPL contengan exactamente los mismos 55 designadores. Todos los
componentes, incluidos U6, L2, D4, C17, C18, C19, R11 y R12, están en TOP;
no hay ningún footprint de componente en BOTTOM. J1 dispone además de un bloqueo independiente de sus
16 pads, redes, orientación y posición del rótulo USB-C.

Para U1–U6 y D1–D4 se ha comprobado que el pad 1 físico, la numeración completa
del encapsulado y las redes coinciden con el datasheet y con el footprint. En
D4 (`PMEG4010BEA,115`) el pin 1/cátodo va a `SW_VBAT` y el pin 2/ánodo a `SW_NODE`.
El generador también valida expresamente las cinco posiciones de pad de U6 para
rechazar un SOT-23-5 espejado, defecto que una comparación de netlist no puede
detectar. Esto confirma la orientación eléctrica dentro de KiCad y evita
invertir un circuito por error en el diseño.

**Comprobación externa todavía necesaria:** un ángulo CPL no tiene significado
universal independiente del origen de la librería de montaje. JLCPCB puede
aplicar a una referencia concreta un offset de 90°, 180° o 270° respecto al
ángulo de KiCad. Por eso, después de cargar Gerbers, BOM y CPL, se debe revisar
en su visor que el marcador de pin 1 de U1–U6 y la polaridad/pinout de D1–D4
coincidan con la imagen del encapsulado. Hasta aceptar esa previsualización no
se debe afirmar que la orientación de montaje de JLCPCB está validada al 100 %.

## Ensayos que cierran la validación del primer ensamblado

No debe marcarse el hardware como «100 % comprobado» hasta registrar, como
mínimo, estos resultados:

1. Sin alimentación: ausencia de cortos entre 5 V, 3,3 V y GND; continuidad y
   polaridad de H/L/C/G desde conectores hasta transceptores y TVS.
2. Alimentado: 5,0 V regulados en la entrada, aproximadamente 6,57 V en
   `SW_VBAT` bajo carga y 3,3 V dentro de tolerancia en U1–U4; medir rizado,
   estabilidad, consumo y ausencia de calentamiento anormal.
3. Osciladores: arranque de Y1/Y2 y frecuencia de 8 MHz en todo el rango de
   alimentación y temperatura que vaya a utilizarse.
4. SPI: lectura/escritura fiable de registros de ambos MCP2515, CS separados,
   interrupciones HS/MS independientes y firmware configurado para cristal de
   8 MHz.
5. JP1/JP2 abiertos: ausencia de dominantes provocados por la placa; cerrados:
   transmisión y recepción en un bus ISO 11898-2 correctamente terminado.
6. JP3 abierto: SW-CAN recesivo; cerrado: medir CANH dominante y RxD con U5
   alimentado desde `SW_VBAT` antes de conectarlo al vehículo.
7. Ensayo progresivo: primero banco, después conexión solo receptora y, por
   último, transmisión controlada en el vehículo concreto.

## Fuentes primarias

- [Microchip MCP2515, DS20001801K](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP2515-Family-Data-Sheet-DS20001801K.pdf)
- [Texas Instruments TCAN3404-Q1](https://www.ti.com/lit/ds/symlink/tcan3404-q1.pdf)
- [Texas Instruments TPS61040-Q1](https://www.ti.com/lit/ds/symlink/tps61040-q1.pdf)
- [onsemi NCV7356](https://www.onsemi.com/download/data-sheet/pdf/ncv7356-d.pdf)
- [onsemi NUP1105L/SZNUP1105L](https://www.onsemi.com/download/data-sheet/pdf/nup1105l-d.pdf)
- [ECS ECX-53Q y variante ECS-80-18-30Q-VY-TR](https://ecsxtal.com/products/crystals/surface-mount-crystals/ecx-53q/)
- [Nexperia PESD2CANFD24L-T](https://assets.nexperia.com/documents/data-sheet/PESD2CANFD24L-T.pdf)
- [GM GMW3122, especificación de CAN de doble hilo](https://www.scribd.com/document/497286868/GMW3122-11-2005-ENS)

