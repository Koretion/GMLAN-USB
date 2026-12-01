# Licencias / Licenses

Copyright © 2026 Koretion

Este repositorio combina tres licencias según el tipo de material.
This repository combines three licenses depending on the type of material.

| Material | Licencia / License | Texto / Text |
| --- | --- | --- |
| Diseño de hardware: esquema, PCB y símbolos de KiCad (`GMLAN_USB.kicad_*`, `sym-lib-table`), `Manufacturing/`, BOM/CPL/DNP y demás `.csv` de `Assembly/`, informes `GMLAN_USB_DRC.txt` y `GMLAN_USB_ERC.txt`, caja (`Enclosure/*.stl`, `Enclosure/*.blend`) | CERN-OHL-S-2.0 | [LICENSE](LICENSE) |
| Firmware (`firmware/**/*.ino`, `firmware/**/*.h`), scripts y software (`*.py`, `*.ps1`) | GPL-3.0-or-later | [LICENSES/GPL-3.0-or-later.txt](LICENSES/GPL-3.0-or-later.txt) |
| Documentación (`*.md`) e imágenes propias (`*.png`, `*.jpg`, `*.svg`) | CC-BY-SA-4.0 | [LICENSES/CC-BY-SA-4.0.txt](LICENSES/CC-BY-SA-4.0.txt) |

## Aviso de hardware abierto / Open hardware notice

Copyright Koretion 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-S v2.

You may redistribute and modify this source and make products using it under
the terms of the CERN-OHL-S v2 (https://ohwr.org/cern_ohl_s_v2.txt).

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING
OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE.
Please see the CERN-OHL-S v2 for applicable conditions.

Source location: https://github.com/Koretion/GMLAN-USB

As per CERN-OHL-S v2 section 4, should you produce hardware based on this
source, you must where practicable maintain the Source Location visible on the
external case of the product or in its documentation.

## Firmware y scripts / Firmware and scripts

Copyright © 2026 Koretion. El firmware y los scripts son software libre: puedes
redistribuirlos y modificarlos bajo los términos de la GNU General Public
License publicada por la Free Software Foundation, versión 3 o (a tu elección)
cualquier versión posterior, sin ninguna garantía.

The firmware and scripts are free software: you can redistribute and/or modify them under
the terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later
version, WITHOUT ANY WARRANTY.

## Material de terceros / Third-party material

- Las hojas de datos y referencias de fabricantes enlazadas pertenecen a sus
  autores. / Linked manufacturer datasheets and references belong to their
  respective owners.
- El `.bin` del firmware incluye componentes de terceros, que conservan sus
  licencias. El código del firmware y las instrucciones de compilación están en
  `firmware/`. / The firmware `.bin` includes third-party components, which keep
  their own licenses. The firmware source and build instructions are in
  `firmware/`:
  - [`mcp_can`](https://github.com/coryjfowler/MCP_CAN_lib) 1.5.1, © Seeed
    Technology Inc. y/and Cory J. Fowler: el código indica LGPL-2.1-or-later y la
    biblioteca incluye el texto de LGPL-3.0. / The source says LGPL-2.1-or-later,
    and the library includes the LGPL-3.0 text.
  - [Arduino core for ESP32](https://github.com/espressif/arduino-esp32) 3.3.11,
    sus bibliotecas y/and its libraries, y/and
    [ESP-IDF](https://github.com/espressif/esp-idf): consulta las licencias y los
    avisos de cada proyecto y sus componentes. / See the licenses and notices for
    each project and its components.

## Contribuciones / Contributions

Si mejoras o adaptas el diseño, se agradece (de forma voluntaria, no como
condición de la licencia) que lo comuniques mediante un issue o pull request.
If you improve or adapt the design, you are kindly asked (voluntarily, not as a
license condition) to share it through an issue or pull request.
