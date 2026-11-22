# Pedido y ensamblado de la PCB

Este directorio contiene el paquete final necesario para fabricar y ensamblar
la placa GMLAN USB. El BOM y el CPL contienen 58 componentes, incluidos los
tres capuchones de los jumpers para montaje manual sobre JP1–JP3.

> **Orientación de J1 confirmada:** instala posteriormente el ESP32-C3 SuperMini
> con la cara de componentes visible, los pines hacia abajo, el USB-C a la
> izquierda y los jumpers TX a la derecha. La fila superior, vista de izquierda
> a derecha, empieza por `5V, GND, 3V3`; coincide con el cableado de J1.

Consulta el contrato completo de montaje y pinout en
[Orientación del ESP32-C3 SuperMini](../ESP32C3_ORIENTATION.md).

## Archivos

| Archivo | Uso |
| --- | --- |
| `GMLAN_USB_GERBERS.zip` | Gerbers y taladros que se suben como diseño de PCB |
| `GMLAN_USB_JLCPCB_BOM.csv` | Lista de componentes para el servicio PCBA |
| `GMLAN_USB_JLCPCB_CPL.csv` | Posiciones, cara y rotación de componentes |
| `GMLAN_USB_MANUAL_ASSEMBLY.csv` | Colocación manual de los tres puentes |
| `GMLAN_USB_GLOBAL_SOURCING.csv` | Piezas que requieren compra anticipada |
| `GMLAN_USB_DNP.csv` | Elementos que no debe montar el fabricante |

Los `.zip` no se guardan en el repositorio: descárgalos de la versión
correspondiente en Releases o genéralos con `generate_manufacturing.py`.

## Configuración recomendada de la PCB

- Material: FR-4 TG155.
- Capas: 4, en el orden `F.Cu / In1.Cu principalmente GND / In2.Cu principalmente 3V3 / B.Cu`; ambas capas interiores contienen corredores locales de otras redes.
- Dimensiones nominales: 42,94 × 59,73 mm.
- Espesor: 1,60 mm.
- Cobre exterior: 1 oz; cobre interior: 0,5 oz.
- Máscara verde y serigrafía blanca.
- Acabado recomendado: ENIG; HASL sin plomo es una alternativa válida.
- Vías cubiertas, sin impedancia controlada y sin invertir las capas internas.
- Solicitar prueba eléctrica completa y confirmación del fichero de producción
  en el primer pedido.

## Archivos que se deben subir

1. Sube `GMLAN_USB_GERBERS.zip` para fabricar la PCB.
2. Selecciona ensamblado por una sola cara: todos los componentes van en TOP.
3. Sube `GMLAN_USB_JLCPCB_BOM.csv` como BOM.
4. Sube `GMLAN_USB_JLCPCB_CPL.csv` como CPL/archivo de colocación.
5. Revisa las instrucciones manuales, DNP y Global Sourcing antes de pagar.

## Alcance del ensamblado

- Deben montarse exactamente los 58 componentes presentes en BOM y CPL.
- Todos los componentes, incluidos U6, L2, D4, C17, C18, C19, R11, R12, R13 y R14, se
  colocan en la cara superior.
- `J1`, el ESP32-C3 SuperMini, lo aporta el usuario y **no debe montarse**.
- `P1` y `P2` sí deben montarse: son dos zócalos hembra 1×8, paso 2,54 mm y
  altura 8,5 mm en los que se conectará posteriormente `J1`.
- `J3`, `J4`, `J5`, `JP1`, `JP2` y `JP3` requieren soldadura THT. Sus códigos
  están catalogados para montaje por ola; selecciona ese proceso en el pedido.
- La huella verificada de `J3–J5` usa paso de 3,50 mm, taladro Ø1,20 mm y pad
  Ø2,00 mm para las patillas de 0,80 × 0,50 mm del `JL124D-35002G01`; el
  dibujo de fabricación y el courtyard reflejan su cuerpo de 7,0 × 7,5 mm.
- Después de soldar los tres `JP`, monta tres capuchones negros
  `X2541-A1NIB` (`C2938578`) sobre JP1, JP2 y JP3. Los tres puentes se entregan
  cerrados, con transmisión habilitada en HS-CAN, MS-CAN y SW-CAN.
- `H1` es un orificio mecánico NPTH aislado de 3,20 mm, no un componente.

## Texto para las observaciones del pedido

Conviene pegar el siguiente texto en inglés para evitar ambigüedades:

> J1 is a client-supplied plug-in ESP32-C3 SuperMini and must not be supplied
> or fitted. Wave/manual-solder P1 and P2
> (KH-2.54FH-1X8P-H8.5, C2905417) into the two 8-hole rows intended for J1, so
> the owner can plug the module in later. Also wave/manual-solder J3, J4 and J5
> (3.50 mm screw terminals) and JP1, JP2 and JP3 (2.54 mm pin headers). After
> soldering, fit three X2541-A1NIB (LCSC C2938578) black 2.54 mm jumper caps
> on JP1, JP2 and JP3. Deliver all three jumpers CLOSED (TX enabled).
> H1 is an isolated 3.20 mm NPTH
> hole. Do not substitute any IC, TVS diode, crystal or inductor without
> approval. Do not swap the two inner copper layers.

## Revisión antes del pago

- Confirma que BOM/CPL contienen exactamente 58 componentes. `JPC1–JPC3`
  comparten centro con JP1–JP3 porque se montan encima tras soldar los headers.
- Comprueba que `J1` no aparece en componentes ni en colocación.
- Comprueba que `P1` y `P2` están centrados sobre las dos filas de ocho agujeros.
- Las coordenadas, cara y rotación del CPL se exportan directamente del PCB y
  sus 58 designadores coinciden con la BOM. Los pinouts y el pad 1 de `U1–U6`
  y `D1–D4` están comprobados dentro de KiCad. Aun así, revisa esas piezas en el
  visor de JLCPCB: su librería puede aplicar un offset angular respecto a KiCad.
- El generador aplica los offsets auditados en el visor de JLCPCB: U1/U3/U5
  quedan a 270°, U2/U4/U6 a 90°, D1/D2 a 0°, D3 a 180°, D4 a 180° y JP1–JP3
  a 0°. Los puntos de pin 1 y la barra de cátodo de D4 permiten verificarlos.
- Comprueba que C11 aparece como 0805 y D4 como SOD-323; no aceptes un cambio
  automático de encapsulado aunque el valor eléctrico coincida.
- Comprueba que los 58 componentes del CPL aparecen en TOP y ninguno en BOTTOM.
- Compra previamente las referencias de `GMLAN_USB_GLOBAL_SOURCING.csv` y no
  aceptes sustituciones paramétricas automáticas.

Para la primera tirada se recomiendan cinco placas ensambladas, validar una
eléctricamente y continuar después con cantidades mayores.
