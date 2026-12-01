# Board ordering costs and issues

[Español](ORDERING_COSTS.es.md)

This document summarises the quoted cost of the JLCPCB pilot order, shipped to
Spain, and the issues found while preparing it.

> **Prices as of 30 November and status as of 1 December 2026:** the components have been bought, but the
> board order has not been paid. The final cost is not known. Prices, stock,
> taxes and fees may change. This is not customs or tax advice.

## Estimated cost

The order includes 5 assembled boards and 2 SLS enclosures. The buyer is a
private individual. The ESP32-C3 SuperMini modules and M3 screws are not
included.

| Item | Amount |
| --- | ---: |
| Boards, assembly and 2 enclosures, after deducting prepaid components | €154.63 |
| DHL DDP shipping | €55.10 |
| VAT and UHF (Union Handling Fee) | €66.90 |
| DHL fee for advancing the taxes | €7.55 |
| Extras charged after the order review | €10.57 |
| **Still to pay, before coupons** | **≈ €295** |
| Components already paid for, including fees (4 purchases) | €109.05 |
| **Estimated total** | **≈ €404** |

With a temporary €9.14 coupon, about €286 would remain to be paid and the total
would be about €395. That is about €79 per board, including the two enclosures.
Sums may differ by one cent due to rounding.

The €109.05 includes spare parts. It therefore does not match the €85.40 of
prepaid components that JLCPCB applies to the order.

**The total may increase because of:**

- the cost of the assembly remark, which has not been quoted yet;
- VAT on the extras, if it applies;
- the RoHS-WEEE (RAEE in Spain) control fee, if it is charged separately;
- a new shipping calculation at checkout.

### Shipping options compared

Amounts still to pay for the same order, before the coupon and extras:

| Shipping | Checkout total | Import costs |
| --- | ---: | --- |
| DHL DDP | €284.19 | Taxes and advance fee included |
| FedEx DDP | €294.90 | Taxes included, no advance fee shown |
| DHL CPT | €178.94 | Paid separately |

With the coupon but without the extras, DHL DDP cost about €275. DHL CPT was
estimated at about €245, including import costs but not the RoHS-WEEE fee. CPT
would therefore only be cheaper if that fee were below about €30. This
comparison assumes that DDP already includes the fee, which is not confirmed.

### Module-based alternative

The [low-cost build using modules](DIY/README.md) cost €13.24 on AliExpress
plus USD 8.80 for the MIKROE-4225, at the prices checked on 30 November 2026,
some of them on offer. Shipping, any customs duties and assembly materials are
extra.

This is not a direct comparison: that price is for one hand-soldered unit without
the PCB's protection. The PCB order includes 5 assembled boards. For a single
unit for personal use, the module-based option costs much less. The author's
prototype has been working in their Astra H for more than two months, in
listen-only mode.

## Issues found

### Components and stock

- **Buying in advance:** some components must be bought beforehand through
  Global Sourcing. This adds fees and can delay the order by several weeks.
- **Spare parts for assembly:** assembly needs more parts than are fitted to the
  boards. The 5 boards use 10 crystals, but JLCPCB required 15.
- **Stock cannot be combined:** there were 7 crystals in personal stock and 12
  in Global Sourcing, but JLCPCB would not combine them. Splitting the BOM line
  did not help, and JLCPCB would not reduce the spare quantity. Another 10 had
  to be bought.
- **Saving the order:** the incomplete order was not saved in the cart and had
  to be created again.

Before buying, check the required quantity, including spares. Buy **all units of
each part from the same stock source**.

### Assembly of crystals Y1 and Y2

Part `C6844210` is an SMD component, but the JLCPCB library marks it as "Wave
Soldering". According to the JLCPCB FAQ, parts with this label are assembled
manually, at a cost of USD 3.50 plus USD 0.0173 per joint. However, on
1 December JLCPCB confirmed in writing that, for this order, they would be
assembled by **SMT at no extra cost**. It did not specifically mention reflow.

**Ask for the same confirmation for your order before paying.** State in the
assembly remark that reflow is preferred, and check the placement when it is
sent for confirmation. C19, Y1 and Y2 had no model in the viewer yet, which
added one day.

The JLCONE placement viewer got stuck on "Processing files...". The placements
could be reviewed on the website.

### Enclosure and insert

- **Lid warning:** "Thin walls detected" is shown, but the JLC3DP viewer would
  not open, so the affected area is not known.
- **Lid dimensions:** the 1.8 mm walls and 2 mm roof are above the general
  1.0 mm minimum given by JLCPCB. The central neck has a 1.3 mm wall, below the
  1.5 mm recommended for protrusions and fasteners. The engraving is 0.5 mm
  deep, while 0.8 mm is recommended.
- **Insert:** the pocket meets the dimensions in the JLC3DP guide. The drawing
  says `Quantity: 1` per lid. If you order several lids, state the total number
  of inserts. For two lids: `1 insert per lid, 2 lids = 2 inserts in total`.
- **Screws:** the combined-shipping notices do not mention JLCMC, so it seems
  that they cannot be included. It is easier to buy them separately.

### Customs and taxes in Spain

- **€150 threshold:** JLCPCB includes prepaid components in the merchandise
  value, which was €240.03. Without the enclosures, it was still about €227. The
  declared value must be accurate, even if part of it has already been paid.
- **DDP:** according to the JLCPCB FAQ, this includes VAT, the UHF and the
  carrier's advance fee. The checkout breakdown showed €62.84 of VAT and €4.07
  of UHF, with no customs duty line.
- **CPT:** import charges are paid separately. For DHL in Spain, the FAQ lists a
  2% fee with a €15 minimum. Confirm the rate with DHL.
- **VAT on components:** the invoices for parts bought in advance had no VAT
  line, so there is no sign that VAT is being charged twice.
- **RoHS-WEEE:** the checkout notice mentions an additional fee for Spain.
  JLCPCB has not confirmed whether it will apply to the shipment. The amount,
  and whether DDP includes it, are also unknown.
- **Possible exception to systematic control:** note NI GA 04/2023 from AEAT
  (the Spanish tax agency) covers shipments of up to 5 units to private
  individuals, subject to other conditions. It is not confirmed that the note is
  still in force or that the carrier applies it. It does not remove legal
  obligations or rule out spot checks.

DDP reduces the risk of further charges, but it **does not guarantee that the
parcel will not be held or that there will be no other costs**.

## Before paying

1. Decide whether the total cost is worthwhile for a prototype: much of it does
   not depend on the number of boards.
2. The minimum is 5 PCBs. Check whether "PCBA Qty" allows only 2 to be
   assembled; this has not been confirmed for this configuration.
3. Compare the final cost, including import costs, with and without enclosures.
4. Check the stock for each line, including spare parts.
5. Ask for written confirmation of how Y1 and Y2 will be soldered, and the cost.
6. Ask whether DDP includes the RoHS-WEEE fee and, if not, how much it would be.
7. Check the declared value, the product descriptions and the final total.
8. Set money aside for possible extra costs. A coupon that is about to expire is
   not a reason to pay while technical questions are still open.

## Sources

Guides checked on 30 November 2026:

- [PCB assembly (JLCPCB)](https://jlcpcb.com/help/article/pcb-assembly-faqs)
- [EU customs reform (JLCPCB)](https://jlcpcb.com/help/article/eu-customs-reform-faq)
- [Customs, duties and taxes (JLCPCB)](https://jlcpcb.com/help/article/customs,-duties-and-taxes)
- [3D printing design (JLC3DP)](https://jlc3dp.com/help/article/3d-printing-design-guideline)
- [Threaded inserts (JLC3DP)](https://jlc3dp.com/help/article/threaded-insert-service)

The remaining information comes from the quotes, invoices, support replies and
checks made for the pilot in November 2026.
