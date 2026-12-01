"""Genera los esquemas SVG del montaje con módulos (español e inglés)."""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent / "images"

INK = "#1b2733"
RED = "#c62828"
GREEN = "#1b7f3b"
BLUE = "#1565c0"
GREY = "#667480"
TAGS = {"3V3": "#d9480f", "5V": "#c2185b", "GND": "#37474f"}


class Svg:
    def __init__(self, width, height, title):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" font-family="Arial, Helvetica, sans-serif" '
            f'role="img">',
            f"<title>{escape(title)}</title>",
            f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        ]
        self.text(30, 42, title, 25, weight="bold")

    def rect(self, x, y, w, h, fill="none", stroke=INK, sw=2, rx=4, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def circle(self, x, y, r, fill="none", stroke=INK, sw=2):
        self.parts.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, points, color=INK, sw=2.5, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        coords = " ".join(f"{x},{y}" for x, y in points)
        self.parts.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" '
            f'stroke-width="{sw}"{extra}/>')

    def text(self, x, y, value, size=16, color=INK, anchor="start", weight="normal"):
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(value)}</text>')

    def lines(self, x, y, values, size=16, color=INK, step=23):
        for index, value in enumerate(values):
            self.text(x, y + index * step, value, size, color)

    def cross(self, x, y, w, h):
        self.line([(x, y), (x + w, y + h)], RED, 5)
        self.line([(x + w, y), (x, y + h)], RED, 5)

    def tag(self, x, y, name):
        self.rect(x, y - 11, 46, 22, TAGS[name], TAGS[name], 1, 4)
        self.text(x + 23, y + 5, name, 14, "#ffffff", "middle", "bold")

    def note(self, y, number, color, values, x=640):
        self.circle(x, y - 6, 16, color, color)
        self.text(x, y, str(number), 17, "#ffffff", "middle", "bold")
        self.lines(x + 30, y, values)

    def badge(self, x, y, number, color):
        self.circle(x, y, 14, color, "#ffffff", 2)
        self.text(x, y + 6, str(number), 16, "#ffffff", "middle", "bold")

    def save(self, name):
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text("\n".join(self.parts + ["</svg>", ""]),
                                encoding="utf-8", newline="\n")


def mcp2515(lang, t):
    s = Svg(1180, 700, t["mcp_title"])
    s.lines(30, 72, [t["mcp_view"]], 15, GREY)
    s.rect(60, 100, 500, 560, "#dcebfa", BLUE, 3, 8)
    # Bornas, J3 y J1 en el borde superior; J4 en el inferior.
    s.rect(85, 110, 150, 85, "#8fbbe8")
    s.text(160, 158, t["terminal"], 15, anchor="middle")
    s.rect(110, 202, 60, 24, "#ffe27a")
    s.text(140, 220, "J3", 14, anchor="middle")
    s.rect(455, 115, 70, 30, "#ffe27a")
    s.text(490, 136, "J1", 15, anchor="middle")
    s.rect(490, 175, 40, 24, "#ffffff")
    s.text(510, 192, "R2", 13, anchor="middle")
    s.rect(85, 265, 150, 62, "#d3d8dc", rx=30)
    s.text(160, 302, "X1 8.000 MHz", 15, anchor="middle")

    # U1: muesca a la izquierda, pads 1-4 abajo y 8-5 arriba.
    pads = [305, 345, 385, 425]
    for index, x in enumerate(pads):
        s.rect(x - 11, 218, 22, 30, "#e8e8e8", sw=1.5, rx=2)
        s.text(x, 212, str(8 - index), 13, GREY, "middle")
        active = index == 3
        s.rect(x - 11, 322, 22, 30, GREEN if active else "#e8e8e8", sw=1.5, rx=2)
        s.text(x, 343, str(index + 1), 14,
               "#ffffff" if active else INK, "middle", "bold")
    s.rect(285, 248, 160, 74, "#ffffff", RED, 2.5, 2, "7 5")
    s.parts.append(f'<path d="M285 276 A10 10 0 0 1 285 296" fill="none" '
                   f'stroke="{RED}" stroke-width="2.5"/>')
    s.cross(305, 256, 120, 58)
    s.text(365, 180, "U1 TJA1050", 17, RED, "middle", "bold")

    # U2: pines 1-9 arriba de derecha a izquierda; 10-18 abajo de izq. a der.
    for index in range(9):
        x = 460 - index * 38
        green = index == 1
        s.rect(x - 8, 412, 16, 24, GREEN if green else "#c9ced3", sw=1, rx=1)
        s.rect(148 + index * 38, 526, 16, 24, "#c9ced3", sw=1, rx=1)
    s.text(460, 429, "1", 13, INK, "middle", "bold")
    s.text(422, 429, "2", 13, "#ffffff", "middle", "bold")
    s.rect(135, 436, 345, 90, "#30363c", rx=3)
    s.circle(462, 452, 5, "#aeb6bd", "#aeb6bd")
    s.text(307, 488, "U2 MCP2515", 20, "#ffffff", "middle", "bold")
    # Pistas existentes: TXCAN (pin 1 a pad 1) y RXCAN (pin 2 a pad 4).
    s.line([(305, 352), (305, 388), (460, 388), (460, 412)], GREY, 2, "5 4")
    s.line([(425, 352), (425, 372), (422, 372), (422, 412)], GREEN, 2, "5 4")

    for index, name in enumerate(["INT", "SCK", "SI", "SO", "CS", "GND", "VCC"]):
        x = 130 + index * 60
        s.text(x, 590, name, 14, anchor="middle")
        s.rect(x - 11, 602, 22, 34, "#ffe27a")
    s.text(75, 622, "J4", 15, anchor="start")

    s.badge(472, 248, 1, RED)
    s.badge(285, 372, 2, RED)
    s.badge(447, 362, 3, GREEN)
    s.badge(540, 130, 4, RED)
    s.badge(530, 602, 5, BLUE)
    s.badge(250, 278, 6, BLUE)
    s.note(130, 1, RED, t["mcp_1"])
    s.note(225, 2, RED, t["mcp_2"])
    s.note(320, 3, GREEN, t["mcp_3"])
    s.note(415, 4, RED, t["mcp_4"])
    s.note(487, 5, BLUE, t["mcp_5"])
    s.note(559, 6, BLUE, t["mcp_6"])
    s.lines(625, 628, t["mcp_check"], 15, GREY, 21)
    s.save(f"1_mcp2515_{lang}.svg")


def sn65(lang, t):
    s = Svg(1180, 480, t["sn_title"])
    s.lines(30, 72, [t["sn_view"]], 15, GREY)
    s.rect(110, 110, 450, 270, "#d5eef0", "#00707a", 3, 6)
    for name, y in (("3.3V", 150), ("GND", 210), ("RX", 270), ("TX", 330)):
        s.line([(40, y), (125, y)], GREY, 7)
        s.text(135, y + 6, name, 16, weight="bold")
    s.line([(40, 330), (40, 375)], TAGS["3V3"])
    s.tag(17, 386, "3V3")
    s.rect(54, 319, 44, 22, "#ffffff", TAGS["3V3"], 2, 2)
    s.text(76, 335, "10k", 14, anchor="middle", weight="bold")
    s.rect(250, 180, 90, 130, "#30363c", rx=3)
    s.text(295, 250, "VP230", 17, "#ffffff", "middle", "bold")
    for y in (195, 225, 255, 285):
        s.rect(230, y, 20, 12, "#c9ced3", sw=1, rx=1)
        s.rect(340, y, 20, 12, "#c9ced3", sw=1, rx=1)
    s.rect(255, 128, 76, 32, "#ffffff")
    s.text(293, 150, "103", 17, anchor="middle")
    s.rect(255, 328, 76, 32, "#ffffff", RED, 3)
    s.text(246, 350, "121", 17, RED, "end", "bold")
    s.cross(258, 331, 70, 26)
    s.rect(380, 205, 36, 80, "#ffe27a")
    s.circle(398, 225, 6, "#d8d8d8")
    s.circle(398, 265, 6, "#d8d8d8")
    s.text(398, 190, "CANH", 15, anchor="middle", weight="bold")
    s.text(398, 310, "CANL", 15, anchor="middle", weight="bold")
    s.rect(445, 140, 110, 210, "#8fbbe8")
    s.circle(500, 195, 25, "#dce3e8")
    s.circle(500, 295, 25, "#dce3e8")
    s.badge(350, 345, 1, RED)
    s.badge(350, 144, 2, BLUE)
    s.badge(430, 245, 3, RED)
    s.badge(195, 300, 4, GREEN)
    s.note(130, 1, RED, t["sn_1"])
    s.note(215, 2, BLUE, t["sn_2"])
    s.note(277, 3, RED, t["sn_3"])
    s.note(362, 4, GREEN, t["sn_4"])
    s.lines(30, 425, t["sn_check"], 15, GREY, 22)
    s.save(f"2_sn65hvd230_{lang}.svg")


def mikroe(lang, t):
    s = Svg(1180, 750, t["mk_title"])
    s.lines(30, 72, [t["mk_view"]], 15, GREY)
    s.rect(130, 100, 340, 610, "#cfeeda", GREEN, 3, 8)
    for index, name in enumerate(["GND", "CANH", "GND", "VIN"]):
        x = 195 + index * 70
        s.rect(x - 33, 110, 66, 62, "#f6b04b")
        s.circle(x, 134, 13, "#e5e5e5")
        s.text(x, 166, name, 14, anchor="middle", weight="bold")
    s.rect(250, 225, 100, 75, "#30363c", rx=3)
    s.text(300, 270, "NCV7356", 16, "#ffffff", "middle", "bold")

    # VCC SEL: se quita la resistencia de 0 ohmios de 5V y se une 3V3 con estaño.
    s.text(300, 372, "VCC SEL", 17, anchor="middle", weight="bold")
    for x in (240, 290, 340):
        s.rect(x, 390, 22, 36, "#d8d8d8", sw=1.5, rx=1)
    s.rect(246, 397, 60, 22, "#b8c0c7", GREEN, 3, 11)
    s.rect(309, 397, 48, 22, "none", RED, 2.5, 2, "5 4")
    s.cross(318, 399, 32, 18)
    s.text(262, 450, "3V3", 15, GREEN, "middle", "bold")
    s.text(342, 450, "5V", 15, RED, "middle", "bold")

    left = ["NC", "MD0", "MD1", "NC", "NC", "NC", "3V3", "GND"]
    right = ["NC", "NC", "TX", "RX", "NC", "NC", "5V", "GND"]
    for index, (a, b) in enumerate(zip(left, right)):
        y = 325 + index * 50
        s.circle(150, y, 9, "#ffffff")
        s.text(168, y + 6, a, 15, weight="bold" if a != "NC" else "normal")
        s.circle(450, y, 9, "#ffffff")
        s.text(432, y + 6, b, 15, anchor="end",
               weight="bold" if b != "NC" else "normal")
        if a in ("MD0", "MD1", "3V3"):
            s.line([(88, y), (141, y)], TAGS["3V3"])
            s.tag(42, y, "3V3")
        elif a == "GND":
            s.line([(88, y), (141, y)], TAGS["GND"])
            s.tag(42, y, "GND")
        if b == "TX":
            s.line([(459, y), (505, y)], GREEN)
            s.text(511, y + 6, "GPIO0", 16, GREEN, weight="bold")
        elif b == "RX":
            s.line([(459, y), (523, y)], TAGS["3V3"])
            s.rect(473, y - 11, 40, 22, "#ffffff", TAGS["3V3"], 2, 2)
            s.text(493, y + 5, "10k", 14, anchor="middle", weight="bold")
            s.tag(523, y, "3V3")
        elif b == "5V":
            s.cross(468, y - 12, 24, 24)
    s.badge(380, 408, 1, RED)
    s.badge(585, 425, 2, GREEN)
    s.badge(588, 475, 3, BLUE)
    s.badge(22, 400, 4, BLUE)
    s.badge(425, 190, 5, BLUE)
    s.badge(512, 625, 6, RED)
    s.note(130, 1, RED, t["mk_1"])
    s.note(248, 2, GREEN, t["mk_2"])
    s.note(320, 3, BLUE, t["mk_3"])
    s.note(392, 4, BLUE, t["mk_4"])
    s.note(464, 5, BLUE, t["mk_5"])
    s.note(536, 6, RED, t["mk_6"])
    s.lines(625, 620, t["mk_check"], 15, GREY, 21)
    s.save(f"3_mikroe_4225_{lang}.svg")


def wiring(lang, t):
    s = Svg(1400, 1000, t["w_title"])
    s.lines(30, 72, t["w_view"], 15, GREY)

    s.rect(40, 120, 230, 790, "#eceff1", INK, 3, 8)
    s.text(155, 155, "ESP32-C3", 20, anchor="middle", weight="bold")
    s.text(155, 178, "SuperMini", 16, anchor="middle")

    pins = {"GPIO6": 215, "GPIO7": 260, "GPIO5": 305, "GPIO10": 350,
            "GPIO3": 395, "GPIO1": 480, "GPIO20": 525, "GPIO0": 690}
    for name, y in pins.items():
        s.text(258, y + 6, name, 16, anchor="end", weight="bold")
    s.text(258, 741, "GPIO4", 16, GREY, "end", "bold")
    s.line([(270, 735), (295, 735)], GREY)
    s.cross(296, 727, 16, 16)
    s.text(320, 741, t["w_nc"], 14, RED)
    for name, y in (("3V3", 790), ("5V", 830), ("GND", 870)):
        s.text(258, y + 6, name, 16, anchor="end", weight="bold")
        s.line([(270, y), (290, y)], TAGS[name])
        s.tag(290, y, name)

    def module(x, y, w, h, title, subtitle, fill):
        s.rect(x, y, w, h, fill, INK, 3, 8)
        s.text(x + w / 2, y + 26, title, 17, anchor="middle", weight="bold")
        s.text(x + w / 2, y + 46, subtitle, 14, GREY, "middle")

    mcp_x, sn_x = 610, 920
    tops = {"HS": 115, "MS": 400}
    offsets = {"SCK": 75, "SI": 105, "SO": 135, "CS": 165, "INT": 195}
    obd = {"HS": ("6", "14"), "MS": ("3", "11")}
    for bus, top in tops.items():
        module(mcp_x, top, 190, 255, "MCP2515", f"{bus}-CAN", "#dcebfa")
        for name, offset in offsets.items():
            s.text(mcp_x + 10, top + offset + 6, name, 15, weight="bold")
        s.tag(mcp_x + 10, top + 235, "3V3")
        s.text(mcp_x + 61, top + 240, "VCC", 12)
        s.tag(mcp_x + 98, top + 235, "GND")
        s.text(mcp_x + 149, top + 240, "GND", 12)

        module(sn_x, top, 190, 255, "SN65HVD230", f"{bus}-CAN", "#d5eef0")
        s.tag(sn_x + 10, top + 235, "3V3")
        s.text(sn_x + 60, top + 240, "3.3V", 12)
        s.tag(sn_x + 98, top + 235, "GND")
        s.text(sn_x + 149, top + 240, "GND", 12)
        # TXCAN queda al aire; TX del SN65 se mantiene alto (recesivo) con 10 kΩ.
        y = top + 70
        s.text(mcp_x + 180, y + 6, t["w_pad"] + "1", 14, GREY, "end", "bold")
        s.line([(mcp_x + 190, y), (mcp_x + 204, y)], GREY)
        s.cross(mcp_x + 205, y - 7, 14, 14)
        y = top + 108
        s.tag(mcp_x + 196, y, "3V3")
        s.line([(mcp_x + 242, y), (sn_x, y)], TAGS["3V3"])
        s.rect(mcp_x + 254, y - 11, 40, 22, "#ffffff", TAGS["3V3"], 2, 2)
        s.text(mcp_x + 274, y + 5, "10k", 14, anchor="middle", weight="bold")
        s.text(sn_x + 10, y + 6, "TX", 15, weight="bold")
        y = top + 155
        s.text(mcp_x + 180, y + 6, t["w_pad"] + "4", 14, anchor="end", weight="bold")
        s.line([(mcp_x + 190, y), (sn_x, y)], "#00838f", 3)
        s.text((mcp_x + 190 + sn_x) / 2, y - 8, "RXCAN", 13, "#00838f", "middle")
        s.text(sn_x + 10, y + 6, "RX", 15, weight="bold")
        for name, pin, offset in (("CANH", obd[bus][0], 108), ("CANL", obd[bus][1], 155)):
            y = top + offset
            s.text(sn_x + 180, y + 6, name, 15, anchor="end", weight="bold")
            s.line([(sn_x + 190, y), (1190, y)], BLUE, 3)
            s.text(1198, y + 6, f"OBD {pin}", 17, BLUE, weight="bold")

    def net(pin, channel, color, targets):
        y0 = pins[pin]
        ys = [y0] + targets
        s.line([(270, y0), (channel, y0)], color)
        s.line([(channel, min(ys)), (channel, max(ys))], color)
        for y in targets:
            s.line([(channel, y), (mcp_x, y)], color)
        for y in sorted(set(ys))[1:-1]:
            s.circle(channel, y, 5, color, color)

    hs, ms = tops["HS"], tops["MS"]
    net("GPIO6", 560, "#e65100", [hs + offsets["SCK"], ms + offsets["SCK"]])
    net("GPIO7", 530, "#2e7d32", [hs + offsets["SI"], ms + offsets["SI"]])
    net("GPIO5", 500, "#1565c0", [hs + offsets["SO"], ms + offsets["SO"]])
    net("GPIO10", 440, "#ad1457", [hs + offsets["CS"]])
    net("GPIO3", 410, "#5d4037", [hs + offsets["INT"]])
    net("GPIO1", 380, "#ad1457", [ms + offsets["CS"]])
    net("GPIO20", 350, "#5d4037", [ms + offsets["INT"]])

    mk_y = 685
    module(mcp_x, mk_y, 500, 250, "MIKROE-4225", "SW-CAN · VCC SEL = 3V3", "#cfeeda")
    net("GPIO0", 470, GREEN, [mk_y + 70])
    s.text(mcp_x + 10, mk_y + 76, "TX", 15, weight="bold")
    for name, tag, offset in (("RX", "3V3", 97), ("MD0", "3V3", 124),
                              ("MD1", "3V3", 151), ("3V3", "3V3", 178),
                              ("GND", "GND", 205), ("VIN", "5V", 232)):
        y = mk_y + offset
        s.text(mcp_x + 10, y + 6, name, 15, weight="bold")
        if name == "RX":
            s.line([(mcp_x - 84, y), (mcp_x, y)], TAGS[tag])
            s.rect(mcp_x - 70, y - 11, 46, 22, "#ffffff", TAGS[tag], 2, 2)
            s.text(mcp_x - 47, y + 5, "10k", 14, anchor="middle", weight="bold")
            s.tag(mcp_x - 130, y, tag)
        else:
            s.line([(mcp_x - 24, y), (mcp_x, y)], TAGS[tag])
            s.tag(mcp_x - 70, y, tag)
    s.lines(mcp_x + 120, mk_y + 120, t["w_vin"], 14, RED, 20)
    for name, pin, offset in (("CANH", "1", 90), ("GND", t["w_gnd"], 205)):
        y = mk_y + offset
        s.text(mcp_x + 490, y + 6, name, 15, anchor="end", weight="bold")
        s.line([(mcp_x + 500, y), (1190, y)], BLUE if name == "CANH" else TAGS["GND"], 3)
        s.text(1198, y + 6, f"OBD {pin}", 17, BLUE, weight="bold")
    s.cross(1200, 955, 18, 18)
    s.text(1226, 970, t["w_16"], 16, RED, weight="bold")
    s.lines(40, 962, t["w_foot"], 15, GREY, 22)
    s.save(f"4_wiring_{lang}.svg")


TEXT = {
    "es": {
        "mcp_title": "1. Preparar cada MCP2515 + TJA1050 (2 unidades)",
        "mcp_view": "Cara de componentes, con J4 abajo. Esquema no a escala.",
        "terminal": "Sin usar",
        "mcp_1": ["QUITAR U1 (TJA1050).",
                  "Es de 5 V. Calienta todas sus patillas",
                  "a la vez y no levantes los pads."],
        "mcp_2": ["Pad 1 de U1 (TXCAN): NO CONECTAR.",
                  "Así no puede transmitir al coche.",
                  "Debe pitar con el pin 1 de U2."],
        "mcp_3": ["Pad 4 de U1 = RXCAN.",
                  "Soldar al pin RX del SN65HVD230.",
                  "Debe pitar con el pin 2 de U2."],
        "mcp_4": ["J1 SIN PUENTE.",
                  "Conecta la resistencia R2 de 120 Ω."],
        "mcp_5": ["J4: VCC a 3,3 V, nunca a 5 V.",
                  "El resto, según el esquema 4."],
        "mcp_6": ["El cristal debe indicar 8.000 (8 MHz)."],
        "mcp_check": ["Líneas discontinuas: pistas que ya tiene la placa.",
                      "Si tu placa es distinta o la continuidad no coincide,",
                      "para y revisa su esquema."],
        "sn_title": "2. Preparar cada SN65HVD230 (2 unidades)",
        "sn_view": "Cara de componentes, con los pines a la izquierda. Esquema no a escala.",
        "sn_1": ["QUITAR la resistencia de 120 Ω.",
                 "Marcada 121 (o 120R), entre CANH y CANL.",
                 "El bus del coche ya tiene terminación."],
        "sn_2": ["NO QUITAR la resistencia 103 (10 kΩ).",
                 "Fija el modo de trabajo del chip."],
        "sn_3": ["NO poner un puente aquí.",
                 "Según los rótulos, son CANH y CANL:",
                 "un puente los pondría en cortocircuito."],
        "sn_4": ["RX al pad 4 de U1. TX a 3,3 V con 10 kΩ.",
                 "TX no va a U1. Alimentar solo a 3,3 V."],
        "sn_check": ["Sin alimentación ni coche, mide entre CANH y CANL: unos 120 Ω antes de quitar la resistencia.",
                     "Después ya no deben medirse 120 Ω, sino un valor mucho mayor (kΩ)."],
        "mk_title": "3. Preparar el MIKROE-4225 (1 unidad)",
        "mk_view": "Cara de componentes, con las bornas arriba. Esquema no a escala.",
        "mk_1": ["VCC SEL: QUITAR la resistencia 0 de 5V",
                 "y UNIR con estaño el centro y 3V3.",
                 "Con 5V, la salida TX podría dañar GPIO0.",
                 "Nunca unas los tres pads."],
        "mk_2": ["TX del MIKROE a GPIO0.",
                 "Es la salida RxD (pin 4) del NCV7356."],
        "mk_3": ["RX a 3V3 con 10 kΩ, NO a GPIO4.",
                 "Así no puede transmitir al coche."],
        "mk_4": ["MD0, MD1 y 3V3 a 3V3; GND a GND.",
                 "MD0 y MD1 altos = modo normal."],
        "mk_5": ["VIN a 5 V (pin 5V del ESP32-C3).",
                 "CANH a SW-CAN, con masa común."],
        "mk_6": ["NO conectar el pin lateral 5V.",
                 "Comparte la red con VIN."],
        "mk_check": ["Antes de alimentar, el pad central de VCC SEL debe pitar",
                     "con el pin 3V3 y no con 5V. Con TX aún sin conectar,",
                     "alimenta y mide TX–GND: no debe superar 3,3 V.",
                     "No te fíes solo de los rótulos: comprueba la continuidad",
                     "de TX con el pin 4 y de RX con el pin 1 del NCV7356."],
        "w_title": "4. Conexión completa (firmware actual, solo escucha)",
        "w_view": ["Conecta entre sí todas las etiquetas iguales (3V3, 5V y GND). Los cruces sin punto no se conectan.",
                   "Los pines están ordenados por función, no por su posición física."],
        "w_nc": "sin conectar",
        "w_pad": "U1 pad ",
        "w_vin": ["VIN a 5 V, no a 12 V.", "Pin lateral 5V: sin conectar."],
        "w_gnd": "4 y 5 (masa)",
        "w_16": "OBD 16: NO",
        "w_foot": ["Pines OBD para el Opel Astra H de pruebas; en otro coche pueden ser distintos. Todo se alimenta por el USB-C.",
                   "Estos GPIO coinciden con los de la PCB GMLAN USB, por lo que los dos montajes usan el mismo firmware."],
    },
    "en": {
        "mcp_title": "1. Prepare each MCP2515 + TJA1050 (2 boards)",
        "mcp_view": "Component side, with J4 at the bottom. Not to scale.",
        "terminal": "Not used",
        "mcp_1": ["REMOVE U1 (TJA1050).",
                  "It is a 5 V part. Heat all its pins",
                  "together and do not lift the pads."],
        "mcp_2": ["U1 pad 1 (TXCAN): DO NOT CONNECT.",
                  "This prevents transmission to the car.",
                  "Must have continuity to U2 pin 1."],
        "mcp_3": ["U1 pad 4 = RXCAN.",
                  "Solder to RX on the SN65HVD230.",
                  "Must have continuity to U2 pin 2."],
        "mcp_4": ["NO JUMPER on J1.",
                  "It connects the 120 Ω resistor R2."],
        "mcp_5": ["J4: VCC to 3.3 V, never to 5 V.",
                  "For the other pins, see diagram 4."],
        "mcp_6": ["The crystal must be marked 8.000 (8 MHz)."],
        "mcp_check": ["Dashed lines: tracks already on the board.",
                      "If your board is different or continuity does not",
                      "match, stop and check its schematic."],
        "sn_title": "2. Prepare each SN65HVD230 (2 boards)",
        "sn_view": "Component side, with the pins on the left. Not to scale.",
        "sn_1": ["REMOVE the 120 Ω resistor.",
                 "Marked 121 (or 120R), across CANH and CANL.",
                 "The car bus already has termination."],
        "sn_2": ["DO NOT REMOVE resistor 103 (10 kΩ).",
                 "It sets the chip's operating mode."],
        "sn_3": ["DO NOT fit a jumper here.",
                 "By their labels, these are CANH and CANL:",
                 "a jumper would short them together."],
        "sn_4": ["RX to U1 pad 4. TX to 3.3 V through 10 kΩ.",
                 "TX does not go to U1. Use 3.3 V only."],
        "sn_check": ["With no power or car connected, measure CANH to CANL: about 120 Ω before removing the resistor.",
                     "Afterwards it must no longer read 120 Ω, but a much higher value (kΩ)."],
        "mk_title": "3. Prepare the MIKROE-4225 (1 board)",
        "mk_view": "Component side, with the terminals at the top. Not to scale.",
        "mk_1": ["VCC SEL: REMOVE the 0 resistor from 5V",
                 "and BRIDGE the centre and 3V3 with solder.",
                 "If set to 5V, TX could damage GPIO0.",
                 "Never bridge all three pads."],
        "mk_2": ["MIKROE TX to GPIO0.",
                 "This is the NCV7356 RxD output (pin 4)."],
        "mk_3": ["RX to 3V3 via 10 kΩ, NOT to GPIO4.",
                 "This prevents transmission to the car."],
        "mk_4": ["MD0, MD1 and 3V3 to 3V3; GND to GND.",
                 "MD0 and MD1 high = normal mode."],
        "mk_5": ["VIN to 5 V (ESP32-C3 5V pin).",
                 "CANH to SW-CAN, with a common ground."],
        "mk_6": ["DO NOT connect the side 5V pin.",
                 "It shares the same net as VIN."],
        "mk_check": ["Before applying power, the centre VCC SEL pad must have",
                     "continuity to the 3V3 pin, but not to 5V. With TX still",
                     "disconnected, apply power and measure TX to GND: it must",
                     "not exceed 3.3 V. Do not rely on the labels alone: check",
                     "TX to NCV7356 pin 4 and RX to pin 1 for continuity."],
        "w_title": "4. Complete wiring (current firmware, listen-only)",
        "w_view": ["Connect all matching labels together (3V3, 5V and GND). Crossings without a dot are not connected.",
                   "Pins are grouped by function, not by physical position."],
        "w_nc": "not connected",
        "w_pad": "U1 pad ",
        "w_vin": ["VIN to 5 V, not 12 V.", "Side 5V pin: not connected."],
        "w_gnd": "4 and 5 (ground)",
        "w_16": "OBD 16: NO",
        "w_foot": ["OBD pins are for the Opel Astra H used for testing; other cars may differ. Everything is powered through USB-C.",
                   "These GPIOs match the GMLAN USB PCB, so both builds use the same firmware."],
    },
}


if __name__ == "__main__":
    for language, strings in TEXT.items():
        for draw in (mcp2515, sn65, mikroe, wiring):
            draw(language, strings)
    print(f"Esquemas guardados en {OUT}")
