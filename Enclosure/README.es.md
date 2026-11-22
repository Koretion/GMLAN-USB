# Caja imprimible

Caja final de dos piezas para la placa GMLAN USB de 42,94 × 59,73 × 1,60 mm.
La orientación de referencia coloca el ESP32-C3 detrás, los bornes CAN delante
y el USB-C en el lateral izquierdo.

![Vista de la caja](GMLAN_USB_enclosure_preview.png)

## Archivos

| Archivo | Uso |
| --- | --- |
| `GMLAN_USB_base_M3.stl` | Base para tornillo M3 avellanado, sin pestañas a presión |
| `GMLAN_USB_lid_M3_insert.stl` | Tapa con alojamiento para inserto roscado M3 |
| `GMLAN_USB_M3_insert_drawing.png` | Plano 2D para adjuntar al pedido del inserto |
| `GMLAN_USB_enclosure_preview.png` | Vista explosionada de referencia |

Los STL son los entregables finales y pueden abrirse directamente en el
laminador. La tapa aparece invertida porque ésa es su orientación de impresión.

Para JLC3DP, carga la base y la tapa como dos piezas independientes. La
cotización comprobada es prácticamente idéntica a la versión panelizada y así
se evitan puentes, marcas de corte y revisiones adicionales.

## Características

- Dimensiones exteriores aproximadas: 52,24 × 69,03 × 25,00 mm.
- Holgura de 0,45 mm alrededor de la PCB.
- Holgura tapa/base de 0,40 mm por lado para absorber la tolerancia SLS sin
  depender de un ajuste a presión.
- Cama perimetral de 2 mm, con dos alivios en el lateral izquierdo para las
  soldaduras pasantes de `J1`; no invade pads ni soldaduras pasantes.
- Cierre central mediante tornillo M3; no quedan pestañas ni cavidades del
  antiguo cierre a presión.
- Pedestal inferior Ø8,00 mm, ajustado a la zona de exclusión mecánica de `H1`
  y libre de componentes y vías.
- Tres aberturas independientes para HS-CAN, MS-CAN y SW-CAN/GMLAN.
- Acceso superior a conectores y destornillador.
- Muesca USB-C de 18,00 mm abierta desde el borde inferior y prolongada a
  través del techo de la tapa. Así el sobremoldeado del cable no queda limitado
  por la separación vertical al techo; la posición incluye los zócalos de
  8,50 mm y el separador plástico de 2,50 mm del SuperMini.
- Seis ranuras de ventilación sobre el ESP32-C3.
- Texto superior grabado 0,50 mm: nombres de canal de 2,35 mm situados junto a
  cada ventana; `H` y `L` independientes de 2,45 mm; `CAN` y `GND`
  independientes de 2,00 mm y separados visualmente.
- Faldón de la tapa alrededor de toda la altura de 7,30 mm de la base, con
  0,40 mm de holgura por lado; el cierre depende del tornillo, no de presión.
- Cinco apoyos interiores segmentados en los laterales y la zona trasera
  descansan sobre el borde superior de la base. Reparten la carga del tornillo
  y evitan que la torreta central y la PCB sean el único camino estructural.
- El tramo lateral ocupado por el USB-C queda totalmente libre de apoyos.
- La torreta conserva 0,05 mm de alivio nominal respecto a la PCB: centra y
  limita la flexión después de asentarse los apoyos perimetrales.
- Variante M3: taladro pasante de 3,40 mm y asiento avellanado de 90° para un
  tornillo M3 × 25 mm de cabeza plana.
- Alojamiento de inserto en la torreta central de la tapa: 3,80 mm de diámetro y
  7,00 mm de profundidad total, con rebaje de entrada Ø5,60 × 0,80 mm para la
  pestaña. Son las cotas publicadas por JLC3DP para el
  `ELH1-M3*5.8*0.56-HD5.56` (cuerpo Ø4,22 mm, longitud 6,40 mm y pestaña
  Ø5,60 mm). El inserto entra desde la cara exterior; el cuello estructural
  Ø6,00 mm de la tapa, que no forma parte del inserto, llega hasta la zona
  libre de `H1`.
- Superficie exterior plana libre de 14 × 14 mm alrededor del inserto y refuerzo
  interior cuadrado de 14 × 14 mm, conforme al área mínima de instalación de
  JLC3DP.
- Ventana superior común para inspeccionar `JP1`, `JP2` y `JP3` sin desmontar
  la tapa: puente colocado = escritura/transmisión habilitada; puente retirado
  = solo lectura.
- La cara inferior no lleva componentes. La base conserva 2,20 mm bajo la PCB
  para las soldaduras pasantes y la tolerancia de montaje.

## Impresión recomendada

- Material: PETG o ASA para uso en vehículo.
- Utiliza PLA solamente para prototipos; puede deformarse por la temperatura.
- Boquilla de 0,4 mm y altura de capa de 0,20 mm.
- Cuatro perímetros, cinco capas superiores e inferiores y 20–30 % de relleno.
- Sin soportes; ambos STL ya están orientados para impresión.
- Compensación de pie de elefante de 0,15–0,25 mm, si está disponible.

Antes de una impresión completa, se recomienda imprimir las primeras 6–8 capas
de la base y comprobar el ajuste de la PCB y de los tres conectores.
Para las primeras cinco unidades confirma además en una prueba física que el
cable USB-C entra libremente y que la tapa no presiona el SuperMini.

## Pedido de la variante M3 en JLC3DP

1. Sube `GMLAN_USB_base_M3.stl` y `GMLAN_USB_lid_M3_insert.stl` y selecciona
   SLS (Nylon) para ambas piezas.
2. Solicita un único inserto `ELH1-M3*5.8*0.56-HD5.56` en la torreta central de
   la tapa. Indica en observaciones:
   `INSERT ON LID CENTRAL BOSS; HOLE Ø3.80 × 7.00 mm`.
   Adjunta `GMLAN_USB_M3_insert_drawing.png` como dibujo 2D.
3. Si seleccionas otro inserto, no confirmes el pedido sin adaptar antes el
   modelo; cada tipo tiene cotas distintas.
4. Usa un tornillo avellanado M3 × 25 mm, preferiblemente inoxidable. Comprueba
   que enrosca al menos 4 mm sin hacer fondo; acórtalo si el inserto elegido lo
   requiere.

## Tornillo que hay que comprar

- Cantidad: **1 por caja**.
- Medida: **M3 × 25 mm**.
- Rosca: **métrica M3, paso 0,50 mm**.
- Cabeza: **plana avellanada de 90°**.
- Norma: **DIN 7991 / ISO 10642**.
- Accionamiento recomendado: **Allen hexagonal de 2 mm**.
- Material recomendado: **acero inoxidable A2**.
- Confirma una referencia equivalente M3 × 25 mm con el proveedor antes del pedido.
- Configuración JLCMC: **SUS304, A2-50, totalmente roscado, sin acabado**.

Texto recomendado para buscar o pedirlo: `Tornillo Allen avellanado M3x25,
paso 0,5, DIN 7991 / ISO 10642, inoxidable A2`. No comprar tornillos de cabeza
cilíndrica, botón o Phillips si se quiere que la cabeza quede enrasada con la
base. No sustituirlo por una variante M6.

## Montaje y apertura

Coloca primero el inserto en la tapa, introduce la PCB alineando `H1`, coloca
la tapa y aprieta el tornillo desde la
cara inferior. Aprieta solo hasta eliminar la holgura; el nylon no necesita un
par elevado.
