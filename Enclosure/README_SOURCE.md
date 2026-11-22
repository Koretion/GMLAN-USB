# Caja imprimible para GMLAN_USB

Caja paramétrica de dos piezas diseñada directamente a partir de
`GMLAN_USB.kicad_pcb` (placa de **42,94 × 59,73 × 1,60 mm**).

La orientación de referencia coincide con `GMLAN_USB_Top.png`: ESP32-C3
arriba, bornes atornillables abajo y USB-C en el lateral izquierdo. Todo el
rotulado de la tapa se lee desde esa misma posición.

## Archivos

- `GMLAN_USB_base_M3.stl`: base inferior M3, ya orientada para imprimir.
- `GMLAN_USB_lid_M3_insert.stl`: tapa M3 con inserto, orientada con la cara exterior sobre la cama.
- `GMLAN_USB_enclosure.blend`: escena editable y vista de conjunto.
- `GMLAN_USB_enclosure_preview.png`: vista explosionada.
- `gmlan_usb_enclosure.py`: fuente paramétrica que regenera todo.

## Qué resuelve el diseño

- Holgura de 0,45 mm alrededor de la PCB.
- Geometría exterior rectangular, sin esquinas ni bordes redondeados.
- Cama perimetral de 2 mm que sostiene el borde de la PCB, con dos alivios en
  el carril izquierdo para dejar libres las soldaduras pasantes de `J1`.
- Cierre mediante un tornillo avellanado M3 y un inserto roscado central en la
  tapa. No conserva pestañas ni alojamientos del cierre a presión anterior.
- Ventana superior para comprobar `JP1`, `JP2` y `JP3` con la tapa montada.
- Tres bocas frontales independientes para HS-CAN, MS-CAN y SW-CAN.
- Bocas y ventanas superiores sobredimensionadas para tolerar conectores algo
  mayores y facilitar tanto el cableado como el acceso del destornillador.
- Muesca USB-C en el lateral izquierdo, mirando la caja con los bornes CAN
  hacia delante. La muesca va desde el borde inferior y atraviesa el techo de
  la tapa, por lo que ésta puede bajar verticalmente y el sobremoldeado del
  cable no queda limitado por la holgura superior. La posición contempla los
  zócalos de 8,50 mm y el separador macho de 2,50 mm. La tapa aparece
  invertida en el laminador porque ésa es su orientación de impresión.
- Seis ranuras de ventilación sobre el ESP32-C3.
- Rotulado superior grabado 0,50 mm: nombres de canal de 2,35 mm pegados a su
  ventana, `H`/`L` independientes de 2,45 mm y `CAN`/`GND` independientes de
  2,00 mm con separación visual explícita.
- Faldón de tapa alrededor de toda la altura de 7,30 mm de la base, con 0,40 mm
  de holgura por lado y cierre mediante tornillo.
- Cinco apoyos interiores cortos en los laterales y la zona trasera descansan
  sobre el borde superior de la base. Al ser segmentados toleran mejor el alabeo
  de impresión. No hay ningún apoyo en el tramo ocupado por la abertura USB-C.
- La torreta central conserva 0,05 mm de alivio nominal sobre la PCB para que
  los apoyos perimetrales reciban primero la carga estructural.

Dimensiones exteriores aproximadas: **52,24 × 69,03 × 25,00 mm**. La ventana
USB-C tiene 18,00 mm de anchura.

## Cierre M3

La tapa se fija desde la cara inferior con un tornillo avellanado M3 × 25 mm. El
inserto se instala desde la cara exterior de la tapa siguiendo el plano PNG.

Tornillo de compra: **M3 × 25 mm, paso 0,50 mm, cabeza plana avellanada de 90°,
DIN 7991 / ISO 10642, Allen de 2 mm**, preferiblemente inoxidable A2. Se necesita
una unidad por caja; JLC3DP instala el inserto, pero no suministra este tornillo.
Confirma la referencia M3 × 25 mm exacta con el proveedor antes del pedido.

## Impresión recomendada

- Material: PETG o ASA para uso en vehículo. PLA sólo para prototipo, ya que
  puede deformarse con la temperatura del habitáculo.
- Boquilla: 0,4 mm; capa: 0,20 mm.
- 4 perímetros, 5 capas superior/inferior, 20–30 % de relleno.
- Sin soportes: ambas piezas ya están orientadas para ello.
- Compensación de pie de elefante: 0,15–0,25 mm si la impresora la admite.

Antes del uso definitivo, imprimir primero una prueba de 6–8 capas de la base
para comprobar la holgura real de la PCB y de los tres conectores. Si queda
demasiado ajustada, aumentar `PCB_CLEARANCE` a 0,55–0,60 mm.

## Regenerar

Con Blender 4.2 o posterior:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' `
  --background --factory-startup --python .\Enclosure\gmlan_usb_enclosure.py
```

Las cotas modificables están al principio del script. Los STL se generan sin
depender del complemento STL de Blender.
