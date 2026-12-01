# Costes y problemas al pedir la placa

[English](ORDERING_COSTS.md)

Este documento resume lo que costaba preparar el piloto en JLCPCB con envío a
España y los problemas encontrados.

> **Precios a 30 de noviembre y estado a 1 de diciembre de 2026:** los componentes están comprados, pero el
> pedido de las placas aún no se ha pagado. El coste final no se conoce. Los
> precios, el stock, los impuestos y las tarifas pueden cambiar. Esto no es
> asesoramiento aduanero ni fiscal.

## Coste estimado

El pedido incluye 5 placas montadas y 2 cajas SLS. El comprador es un
particular. No incluye los ESP32-C3 SuperMini ni los tornillos M3.

| Concepto | Importe |
| --- | ---: |
| Placas, montaje y 2 cajas, con los componentes prepagados ya descontados | 154,63 € |
| Envío DHL DDP | 55,10 € |
| IVA y tasa UHF | 66,90 € |
| Comisión de DHL por adelantar los impuestos | 7,55 € |
| Extras que se cobran tras la revisión del pedido | 10,57 € |
| **Pendiente de pago, sin cupones** | **≈ 295 €** |
| Componentes ya pagados, con gastos (4 compras) | 109,05 € |
| **Total estimado** | **≈ 404 €** |

Con un cupón temporal de 9,14 €, quedarían por pagar unos 286 € y el total
sería de unos 395 €, es decir, unos 79 € por placa con las dos cajas incluidas.
Las sumas pueden variar un céntimo por el redondeo.

Los 109,05 € incluyen piezas sobrantes. Por eso no coinciden con los 85,40 € de
componentes prepagados que JLCPCB aplica al pedido.

**El total puede aumentar por:**

- el coste de la nota de montaje, pendiente de presupuesto;
- el IVA sobre los extras, si se aplica;
- la tasa de control RoHS-RAEE, si se cobra aparte;
- un nuevo cálculo del envío al pagar.

### Opciones de envío comparadas

Totales pendientes de pago para el mismo pedido, sin el cupón ni los extras:

| Envío | Total en el pago | Importación |
| --- | ---: | --- |
| DHL DDP | 284,19 € | Impuestos y comisión incluidos |
| FedEx DDP | 294,90 € | Impuestos incluidos, sin comisión visible |
| DHL CPT | 178,94 € | Se paga aparte |

Con el cupón, pero sin los extras, DHL DDP costaba unos 275 €. DHL CPT se
estimaba en unos 245 €, con los gastos de importación pero sin la tasa
RoHS-RAEE. Por tanto, CPT solo saldría más barato si esa tasa fuera inferior a
unos 30 €. Esta comparación supone que DDP ya incluye la tasa, algo que no está
confirmado.

### Alternativa con módulos

El [montaje económico con módulos](DIY/README.es.md) costaba 13,24 € en
AliExpress más 8,80 USD del MIKROE-4225, con los precios consultados el 30 de
noviembre de 2026, algunos en oferta. Los gastos de envío, los posibles aranceles
y los materiales de montaje van aparte.

No es una comparación directa: ese precio es para una unidad soldada a mano y sin
las protecciones de la PCB. El pedido de la PCB incluye 5 placas montadas. Para
una sola unidad de uso personal, la opción con módulos requiere gastar mucho
menos. El prototipo del autor lleva más de dos meses funcionando en su Astra H,
en modo de solo escucha.

## Problemas encontrados

### Componentes y stock

- **Compra anticipada:** algunos componentes hay que comprarlos antes mediante
  Global Sourcing. Esto añade gastos y puede retrasar el pedido varias semanas.
- **Piezas de reserva:** el montaje necesita más unidades de las que llevan las
  placas. Las 5 placas llevan 10 cristales, pero JLCPCB pedía 15.
- **El stock no se combina:** había 7 cristales en el inventario personal y 12
  en Global Sourcing, pero JLCPCB no permitió sumarlos. Dividir la línea del BOM
  no sirvió y tampoco aceptaron reducir las piezas de reserva. Hubo que comprar
  otros 10.
- **Guardado del pedido:** el pedido incompleto no quedó guardado en el carrito
  y hubo que volver a crearlo.

Antes de comprar, comprueba la cantidad con las piezas de reserva. Compra **todas
las unidades de cada referencia en el mismo inventario**.

### Montaje de los cristales Y1 e Y2

El componente `C6844210` es SMD, pero la biblioteca de JLCPCB lo marca como
"Wave Soldering". Según su FAQ, las piezas con esa marca se montan manualmente,
con un coste de 3,50 USD más 0,0173 USD por unión. Sin embargo, el 1 de diciembre
JLCPCB confirmó por escrito que, en este pedido, se montarían por **SMT y sin
coste adicional**. No mencionó expresamente el reflow.

**Pide la misma confirmación para tu pedido antes de pagar.** Incluye en las
observaciones que prefieres reflow y revisa la colocación cuando la envíen para
confirmarla. C19, Y1 e Y2 aún no tenían modelo en el visor, lo que añadía un día.

El visor de colocación de JLCONE se quedó bloqueado en "Processing files...".
La web sí permitió revisar las colocaciones.

### Caja e inserto

- **Aviso de la tapa:** aparece "Thin walls detected", pero el visor de JLC3DP
  no se pudo abrir y no se sabe qué zona lo provoca.
- **Medidas de la tapa:** las paredes de 1,8 mm y el techo de 2 mm superan el
  mínimo general de 1,0 mm indicado por JLCPCB. El cuello central tiene una
  pared de 1,3 mm, menos de los 1,5 mm recomendados para salientes y fijaciones.
  El grabado tiene 0,5 mm de profundidad, frente a los 0,8 mm recomendados.
- **Inserto:** el alojamiento cumple las medidas de la guía de JLC3DP. El plano
  indica `Quantity: 1` por tapa. Si pides varias tapas, indica el total de
  insertos. Por ejemplo, para dos: `1 insert per lid, 2 lids = 2 inserts in total`.
- **Tornillos:** los avisos de envío combinado no mencionan JLCMC, por lo que
  parece que no se pueden incluir. Es más sencillo comprarlos aparte.

### Aduanas e impuestos en España

- **Límite de 150 €:** JLCPCB incluye los componentes prepagados en el valor de
  la mercancía, que era de 240,03 €. Sin las cajas seguía siendo de unos 227 €.
  El valor declarado debe ser correcto, aunque parte ya esté pagada.
- **DDP:** según la FAQ de JLCPCB, incluye el IVA, la tasa UHF y la comisión del
  transportista. El desglose del pago mostraba 62,84 € de IVA y 4,07 € de UHF,
  sin una línea de aranceles.
- **CPT:** las tasas de importación se pagan aparte. Para DHL España, la FAQ
  indica una comisión del 2 %, con un mínimo de 15 €. Confirma la tarifa con DHL.
- **IVA de los componentes:** las facturas de compra anticipada no tenían una
  línea de IVA, por lo que no hay indicios de que se cobre dos veces.
- **RoHS-RAEE:** el aviso del pago menciona una tasa adicional para España.
  JLCPCB no ha confirmado si se aplicará al envío. Tampoco se sabe cuánto
  costaría ni si DDP la incluye.
- **Posible excepción al control sistemático:** la nota NI GA 04/2023 de la AEAT
  contempla envíos a particulares de hasta 5 unidades, con más condiciones. No
  se ha confirmado que siga vigente ni que el transportista la aplique. Tampoco
  elimina las obligaciones legales ni evita inspecciones puntuales.

DDP reduce el riesgo de pagos adicionales, pero **no garantiza que el paquete no
se retenga ni que no haya otros cargos**.

## Antes de pagar

1. Valora si el coste total compensa para un prototipo: gran parte no depende
   del número de placas.
2. El mínimo es de 5 PCB. Comprueba si "PCBA Qty" permite montar solo 2; no se
   ha confirmado para esta configuración.
3. Compara el coste final, incluida la importación, con y sin cajas.
4. Comprueba el stock de cada línea y las piezas de reserva.
5. Pide por escrito el método de soldadura de Y1 e Y2 y su coste.
6. Pregunta si DDP incluye la tasa RoHS-RAEE y cuánto costaría si no la incluye.
7. Revisa el valor declarado, la descripción de los productos y el total final.
8. Reserva dinero para posibles gastos adicionales. Que un cupón esté a punto
   de caducar no es motivo para pagar con dudas técnicas sin resolver.

## Fuentes

Guías consultadas el 30 de noviembre de 2026:

- [Montaje de PCB (JLCPCB)](https://jlcpcb.com/help/article/pcb-assembly-faqs)
- [Reforma aduanera de la UE (JLCPCB)](https://jlcpcb.com/help/article/eu-customs-reform-faq)
- [Aduanas e impuestos (JLCPCB)](https://jlcpcb.com/help/article/customs,-duties-and-taxes)
- [Diseño para impresión 3D (JLC3DP)](https://jlc3dp.com/help/article/3d-printing-design-guideline)
- [Insertos roscados (JLC3DP)](https://jlc3dp.com/help/article/threaded-insert-service)

El resto procede de los presupuestos, las facturas, las respuestas del soporte y
las comprobaciones del piloto realizadas en noviembre de 2026.
