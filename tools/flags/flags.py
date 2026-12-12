# SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
# SPDX-License-Identifier: GPL-3.0-or-later

# The colors here are each flag's own; the canvas moves them to the Breeze
# palette. Twemoji elements are numbered as --dump lists them.

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import twemoji
from canvas import PENTAGRAM, Canvas, Sel, els, place, rng, snap_in, snap_width, tail
from svgpath import Box, format_path, parse_path, round_half_away, transform_path

WHITE = "#ffffff"
BLACK = "#000000"


Draw = Callable[[Canvas], None]


@dataclass(frozen=True)
class Spec:
    draw: Draw
    square: bool = False


SPECS: dict[str, Spec] = {}


def flag(code: str, square: bool = False) -> Callable[[Draw], Draw]:
    def register(draw: Draw) -> Draw:
        SPECS[code] = Spec(draw, square)
        return draw

    return register


def alternate(n: int, a: str, b: str) -> list[str]:
    return [b if i % 2 else a for i in range(n)]


def right(c: Canvas) -> float:
    return c.left + c.width


def bottom(c: Canvas) -> float:
    return c.top + c.height


@flag("af")
def draw_af(c: Canvas) -> None:
    c.vs([BLACK, "#d32011", "#007a36"])
    c.fit(rng(3, 13))


@flag("al")
def draw_al(c: Canvas) -> None:
    c.field("#e41e20")
    c.fit(rng(1, 2))


@flag("am")
def draw_am(c: Canvas) -> None:
    c.hs(["#d90012", "#0033a0", "#f2a800"])


@flag("at")
def draw_at(c: Canvas) -> None:
    c.hs(["#c8102e", WHITE, "#c8102e"])


@flag("au")
def draw_au(c: Canvas) -> None:
    c.field("#012169")
    c.union_jack(0, 0, 0.5, 0.5)
    c.stretch(els(1))


@flag("az")
def draw_az(c: Canvas) -> None:
    c.hs(["#00b5e2", "#ef3340", "#509e2f"])
    c.fit(els(2))


@flag("ba")
def draw_ba(c: Canvas) -> None:
    c.field("#002395")
    c.poly("#fecb00", 11 / 36, 0, 28 / 36, 0, 28 / 36, 1)
    c.stretch(els(1))


@flag("bd")
def draw_bd(c: Canvas) -> None:
    c.field("#006a4e")
    c.disc(0.45, 0.5, 1 / 3, "#f42a41")


@flag("be")
def draw_be(c: Canvas) -> None:
    c.vs([BLACK, "#fdda24", "#ef3340"])


@flag("bg")
def draw_bg(c: Canvas) -> None:
    c.hs([WHITE, "#00966e", "#d62612"])


@flag("br")
def draw_br(c: Canvas) -> None:
    c.field("#009b3a")
    c.poly("#fedf00", 0.9091, 0.5, 0.5, 0.9278, 0.0909, 0.5, 0.5, 0.0721)
    c.fit(rng(2, 6))


@flag("bt")
def draw_bt(c: Canvas) -> None:
    c.field("#ff4e12")
    c.poly("#ffd520", 0, 0, 1, 0, 0, 1)
    c.fit(els(2))


@flag("bw")
def draw_bw(c: Canvas) -> None:
    c.hs(["#75aadb", WHITE, BLACK, WHITE, "#75aadb"], 9, 1, 4, 1, 9)


@flag("by")
def draw_by(c: Canvas) -> None:
    c.hs(["#c8313e", "#4aa657"], 2, 1)
    c.rect(0, 0, 6 / 36, 1, WHITE)
    c.stretch(els(3))


@flag("ca")
def draw_ca(c: Canvas) -> None:
    c.vs(["#d52b1e", WHITE, "#d52b1e"], 1, 2, 1)
    c.fit(els(2))


@flag("cd")
def draw_cd(c: Canvas) -> None:
    c.field("#007fff")
    c.slant(0.9154, 0.0846, 0.1558, "#f7d618")
    c.slant(0.9154, 0.0846, 0.1038, "#ce1021")
    c.star(0.1825, 0.246, 0.2, 0, "#f7d618")


@flag("ch", square=True)
def draw_ch(c: Canvas) -> None:
    c.field("#da291c")
    # The arms are 6/32 of the height wide, and the cross is 20/32 across.
    cx, cy = c.left + c.width / 2, c.top + c.height / 2
    w, length = snap_width(cy, 6 / 32 * c.height), snap_width(cy, 20 / 32 * c.height)
    x0, x1 = place(cx, length)
    y0, y1 = place(cy, w)
    c.rect_px(x0, y0, x1, y1, WHITE)
    x0, x1 = place(cx, w)
    y0, y1 = place(cy, length)
    c.rect_px(x0, y0, x1, y1, WHITE)


@flag("cm")
def draw_cm(c: Canvas) -> None:
    c.vs(["#007a5e", "#ce1126", "#fcd116"])
    c.star(0.5, 0.5, 0.15, 0, "#fcd116")


@flag("cn")
def draw_cn(c: Canvas) -> None:
    yellow = "#ffff00"
    c.field("#ee1c25")
    # On a 30x20 grid, the large star is at (5, 5) with a radius of 3. The small
    # ones have a radius of 1 and point at it.
    bx, by = c.x(5 / 30), c.y(5 / 20)
    c.star_px(5, PENTAGRAM, bx, by, 3 / 20 * c.height, 0, yellow)
    for px, py in ((10, 2), (12, 4), (12, 7), (10, 9)):
        sx, sy = c.x(px / 30), c.y(py / 20)
        rot = math.atan2(bx - sx, sy - by) * 180 / math.pi
        c.star_px(5, PENTAGRAM, sx, sy, 1 / 20 * c.height, rot, yellow)


@flag("cz")
def draw_cz(c: Canvas) -> None:
    c.hs([WHITE, "#d7141a"])
    c.poly("#11457e", 0, 0, 0.5, 0.5, 0, 1)


@flag("de")
def draw_de(c: Canvas) -> None:
    c.hs([BLACK, "#dd0000", "#ffce00"])


@flag("dk")
def draw_dk(c: Canvas) -> None:
    c.field("#c8102e")
    c.nordic(14 / 28, 4 / 28, WHITE, 0, "")


@flag("dz")
def draw_dz(c: Canvas) -> None:
    c.vs(["#006233", WHITE])
    c.fit(rng(2, 3))


@flag("ee")
def draw_ee(c: Canvas) -> None:
    c.hs(["#0072ce", BLACK, WHITE])


@flag("eg")
def draw_eg(c: Canvas) -> None:
    c.hs(["#ce1126", WHITE, BLACK])
    c.fit(rng(3, 9))


@flag("epo")
def draw_epo(c: Canvas) -> None:
    # The canton is square and half the flag high.
    green = "#009900"
    c.field(green)
    side = math.floor(c.height / 2)
    c.rect_px(c.left, c.top, c.left + side, c.top + side, WHITE)
    c.star_px(5, PENTAGRAM, c.left + side / 2, c.top + side / 2, 0.35 * side, 0, green)


@flag("es")
def draw_es(c: Canvas) -> None:
    c.hs(["#aa151b", "#f1bf00", "#aa151b"], 1, 2, 1)
    c.fit(rng(2, 8))


@flag("et")
def draw_et(c: Canvas) -> None:
    c.hs(["#078930", "#fcdd09", "#da121a"])
    c.fit(rng(3, 4))


@flag("eu")
def draw_eu(c: Canvas) -> None:
    c.field("#003399")
    c.fit(els(1))


@flag("fi")
def draw_fi(c: Canvas) -> None:
    c.field(WHITE)
    c.nordic(6.5 / 11, 3 / 11, "#002f6c", 0, "")


@flag("fo")
def draw_fo(c: Canvas) -> None:
    c.field(WHITE)
    c.nordic(8 / 16, 4 / 16, "#0065bd", 2 / 16, "#ef303e")


@flag("fr")
def draw_fr(c: Canvas) -> None:
    c.vs(["#002654", WHITE, "#ce1126"])


@flag("gb")
def draw_gb(c: Canvas) -> None:
    c.union_jack(0, 0, 1, 1)


@flag("ge")
def draw_ge(c: Canvas) -> None:
    c.field(WHITE)
    cx, cy = c.left + c.width / 2, c.top + c.height / 2
    c.cross(c.flag_box(), cx, cy, 0.2 * c.height, "#ff0000", 0, "")
    for i in (2, 4, 6, 8):
        c.fit(els(i))


@flag("gh")
def draw_gh(c: Canvas) -> None:
    c.hs(["#ce1126", "#fcd116", "#006b3f"])
    c.star(0.5, 0.52, 0.17, 0, BLACK)


@flag("gn")
def draw_gn(c: Canvas) -> None:
    c.vs(["#ce1126", "#fcd116", "#009460"])


@flag("gr")
def draw_gr(c: Canvas) -> None:
    blue = "#0d5eaf"
    b = c.hs(alternate(9, blue, WHITE))
    # The canton is square and five stripes high, its cross one stripe wide.
    side = b[5] - c.top
    c.rect_px(c.left, c.top, c.left + side, b[5], blue)
    c.rect_px(c.left, b[2], c.left + side, b[3], WHITE)
    w = b[3] - b[2]
    c.rect_px(c.left + (side - w) / 2, c.top, c.left + (side + w) / 2, b[5], WHITE)


@flag("hr")
def draw_hr(c: Canvas) -> None:
    c.hs(["#ff0000", WHITE, "#171796"])
    c.fit(rng(3, 6))


@flag("hu")
def draw_hu(c: Canvas) -> None:
    c.hs(["#ce2939", WHITE, "#477050"])


@flag("id")
def draw_id(c: Canvas) -> None:
    c.hs(["#ce1126", WHITE])


@flag("ie")
def draw_ie(c: Canvas) -> None:
    c.vs(["#169b62", WHITE, "#ff883e"])


@flag("il")
def draw_il(c: Canvas) -> None:
    blue = "#0038b8"
    c.field(WHITE)
    c.rect(0, 15 / 160, 1, 40 / 160, blue)
    c.rect(0, 120 / 160, 1, 145 / 160, blue)
    c.fit([tail(5, 1)])


@flag("in")
def draw_in(c: Canvas) -> None:
    c.hs(["#ff9933", WHITE, "#138808"])
    c.fit(rng(3, 6))


@flag("iq")
def draw_iq(c: Canvas) -> None:
    c.hs(["#ce1126", WHITE, BLACK])
    c.fit(els(3))


@flag("ir")
def draw_ir(c: Canvas) -> None:
    # Twemoji's light lines stand for the bands of script along the white stripe.
    c.hs(["#239f40", "#7bc58c", WHITE, "#e96667", "#da0000"], 7, 1, 10, 1, 7)
    c.fit(els(4))


@flag("is")
def draw_is(c: Canvas) -> None:
    c.field("#02529c")
    c.nordic(9 / 18, 4 / 18, WHITE, 2 / 18, "#dc1e35")


@flag("it")
def draw_it(c: Canvas) -> None:
    c.vs(["#009246", WHITE, "#ce2b37"])


@flag("jp")
def draw_jp(c: Canvas) -> None:
    c.field(WHITE)
    c.disc(0.5, 0.5, 0.3, "#bc002d")


@flag("ke")
def draw_ke(c: Canvas) -> None:
    c.hs([BLACK, WHITE, "#bb0000", WHITE, "#006600"], 6, 1, 4, 1, 6)
    c.fit(rng(4, 10))


@flag("kg")
def draw_kg(c: Canvas) -> None:
    c.field("#e8112d")
    c.fit(rng(1, 3))


@flag("kh")
def draw_kh(c: Canvas) -> None:
    c.hs(["#032ea1", "#e00025", "#032ea1"], 1, 2, 1)
    c.fit(rng(2, 3))


@flag("kr")
def draw_kr(c: Canvas) -> None:
    c.field(WHITE)
    c.fit(rng(1, 3))


@flag("kz")
def draw_kz(c: Canvas) -> None:
    c.field("#00afca")
    c.fit(rng(1, 2))
    c.fit(els(3))


@flag("la")
def draw_la(c: Canvas) -> None:
    c.hs(["#ce1126", "#002868", "#ce1126"], 1, 2, 1)
    c.disc(0.5, 0.5, 0.2, WHITE)


@flag("lk")
def draw_lk(c: Canvas) -> None:
    # The yellow border and divider are one pixel wide, so that they stay visible.
    # This teal is nearer the blues, but reads as a green.
    c.pin("#00534e", "#176839")
    c.field("#ffbe29")
    g = round_half_away(4 / 36 * c.width)
    x, y0, y1 = c.left + 1, c.top + 1, bottom(c) - 1
    c.rect_px(x, y0, x + g, y1, "#00534e")
    c.rect_px(x + g, y0, x + 2 * g, y1, "#eb7400")
    c.rect_px(x + 2 * g + 1, y0, right(c) - 1, y1, "#8d153a")
    c.into(els(4), Box(10, 6, 35, 30), Box(x + 2 * g + 1, y0, right(c) - 1, y1))


@flag("lt")
def draw_lt(c: Canvas) -> None:
    c.hs(["#fdb913", "#006a44", "#c1272d"])


@flag("lv")
def draw_lv(c: Canvas) -> None:
    c.hs(["#9e3039", WHITE, "#9e3039"], 2, 1, 2)


@flag("ma")
def draw_ma(c: Canvas) -> None:
    c.field("#c1272d")
    c.fit(els(1))


@flag("md")
def draw_md(c: Canvas) -> None:
    c.vs(["#0046ae", "#ffd200", "#cc092f"])
    c.fit(rng(3, 10))


@flag("me")
def draw_me(c: Canvas) -> None:
    c.field("#d4af3a")
    b = max(1.0, round_half_away(0.05 * c.height))
    c.rect_px(c.left + b, c.top + b, right(c) - b, bottom(c) - b, "#c40308")
    c.fit(rng(2, 7))


@flag("mk")
def draw_mk(c: Canvas) -> None:
    red, yellow = "#d20000", "#ffe600"
    c.field(red)
    # The rays run from the center to the edges, as on the Twemoji flag.
    for ray in (
        (1, 0.4038, 1, 0.5962),
        (0, 0.4038, 0, 0.5962),
        (0.4444, 0, 0.5556, 0),
        (0.4444, 1, 0.5556, 1),
        (0.8472, 0, 1, 0),
        (0, 0, 0.1528, 0),
        (0.8472, 1, 1, 1),
        (0, 1, 0.1528, 1),
    ):
        c.poly(yellow, 0.5, 0.5, *ray)
    c.disc(0.5, 0.5, 4.38 / 26, red)
    c.disc(0.5, 0.5, 3.357 / 26, yellow)


@flag("ml")
def draw_ml(c: Canvas) -> None:
    c.vs(["#14b53a", "#fcd116", "#ce1126"])


@flag("mm")
def draw_mm(c: Canvas) -> None:
    c.hs(["#fecb00", "#34b233", "#ea2839"])
    c.star(0.5, 0.55, 0.44, 0, WHITE)


@flag("mn")
def draw_mn(c: Canvas) -> None:
    c.vs(["#c4272f", "#015197", "#c4272f"])
    c.fit(els(2))


@flag("mt")
def draw_mt(c: Canvas) -> None:
    c.vs([WHITE, "#cf142b"])
    c.fit(rng(2, 10))


@flag("mv")
def draw_mv(c: Canvas) -> None:
    c.field("#d21034")
    m = 0.25 * c.height / c.width
    c.rect(m, 0.25, 1 - m, 0.75, "#007e3a")
    c.fit(els(2))


@flag("mx")
def draw_mx(c: Canvas) -> None:
    c.vs(["#006847", WHITE, "#ce1126"])
    c.fit(rng(3, 10))


@flag("my")
def draw_my(c: Canvas) -> None:
    b = c.hs(alternate(14, "#cc0001", WHITE))
    c.rect_px(c.left, c.top, snap_in(c.left, c.width, c.x(0.5)), b[8], "#010066")
    c.fit(rng(3, 4))


@flag("ng")
def draw_ng(c: Canvas) -> None:
    c.vs(["#008751", WHITE, "#008751"])


@flag("nl")
def draw_nl(c: Canvas) -> None:
    c.hs(["#ae1c28", WHITE, "#21468b"])


@flag("no")
def draw_no(c: Canvas) -> None:
    c.field("#ba0c2f")
    c.nordic(8 / 16, 4 / 16, WHITE, 2 / 16, "#00205b")


@flag("np")
def draw_np(c: Canvas) -> None:
    # The two pennants are not stretched, and their hoist is on a pixel edge. The
    # lighting follows the outline instead of the flag's rectangle.
    x0, x1 = 8.0, 27.796
    s = c.height / 26
    left = round_half_away(c.left + (c.width - (x1 - x0) * s) / 2)
    dx, dy = left - x0 * s, c.top - 5 * s
    c.add_nodes(c.tw_nodes(rng(0, 2)), s, s, dx, dy)
    segs = parse_path(twemoji.elements("np")[0].attrs["d"])
    c.outline = format_path(transform_path(segs, s, s, dx, dy))
    c.bottom_x0, c.bottom_x1 = left, left + (x1 - x0) * s


@flag("nz")
def draw_nz(c: Canvas) -> None:
    c.field("#012169")
    c.union_jack(0, 0, 0.5, 0.5)
    c.stretch(rng(1, 8))


@flag("ph")
def draw_ph(c: Canvas) -> None:
    c.hs(["#0038a8", "#ce1126"])
    c.poly(WHITE, 0, 0, 0.5286, 0.5, 0, 1)
    c.stretch(rng(3, 4))


@flag("pk")
def draw_pk(c: Canvas) -> None:
    c.vs([WHITE, "#01411c"], 1, 3)
    c.fit(rng(2, 3))


@flag("pl")
def draw_pl(c: Canvas) -> None:
    c.hs([WHITE, "#dc143c"])


@flag("pt")
def draw_pt(c: Canvas) -> None:
    c.vs(["#006600", "#ff0000"], 2, 3)
    c.fit(rng(2, 7))


@flag("ro")
def draw_ro(c: Canvas) -> None:
    c.vs(["#002b7f", "#fcd116", "#ce1126"])


@flag("rs")
def draw_rs(c: Canvas) -> None:
    c.hs(["#c6363c", "#0c4076", WHITE])
    c.fit([tail(2, 1), *rng(3, 13)])


@flag("ru")
def draw_ru(c: Canvas) -> None:
    c.hs([WHITE, "#0039a6", "#d52b1e"])


@flag("sa")
def draw_sa(c: Canvas) -> None:
    c.field("#006c35")
    c.fit(els(1))


@flag("se")
def draw_se(c: Canvas) -> None:
    c.field("#006aa7")
    c.nordic(6 / 10, 2 / 10, "#fecc00", 0, "")


@flag("si")
def draw_si(c: Canvas) -> None:
    c.hs([WHITE, "#005da4", "#ed1c24"])
    c.fit(rng(3, 6))


@flag("sk")
def draw_sk(c: Canvas) -> None:
    c.hs([WHITE, "#0b4ea2", "#ee1c25"])
    c.fit(rng(3, 6))


@flag("sn")
def draw_sn(c: Canvas) -> None:
    c.vs(["#00853f", "#fdef42", "#e31b23"])
    c.star(0.5, 0.52, 0.15, 0, "#00853f")


@flag("sy")
def draw_sy(c: Canvas) -> None:
    c.hs(["#007a3d", WHITE, BLACK])
    for u in (0.264, 0.5, 0.736):
        c.star(u, 0.52, 0.12, 0, "#ce1126")


@flag("tg")
def draw_tg(c: Canvas) -> None:
    b = c.hs(alternate(5, "#006a4e", "#ffce00"))
    side = b[3] - c.top
    c.rect_px(c.left, c.top, c.left + side, b[3], "#d21034")
    c.star_px(5, PENTAGRAM, c.left + side / 2, c.top + side * 0.53, side / 3, 0, WHITE)


@flag("th")
def draw_th(c: Canvas) -> None:
    c.hs(["#a51931", WHITE, "#2d2a4a", WHITE, "#a51931"], 1, 1, 2, 1, 1)


@flag("tj")
def draw_tj(c: Canvas) -> None:
    c.hs(["#cc0000", WHITE, "#006600"], 2, 3, 2)
    c.fit(els(3))


@flag("tm")
def draw_tm(c: Canvas) -> None:
    c.field("#00843d")
    c.rect(4 / 36, 0, 11 / 36, 1, "#d22630")
    c.stretch(rng(2, 14) + rng(17, 18))
    c.fit(rng(15, 16))


@flag("tr")
def draw_tr(c: Canvas) -> None:
    c.field("#e30a17")
    c.fit(els(1))


@flag("tw")
def draw_tw(c: Canvas) -> None:
    c.field("#fe0000")
    c.rect(0, 0, 0.5, 0.5, "#000095")
    c.fit([tail(1, 1), Sel(2), Sel(3)])


@flag("tz")
def draw_tz(c: Canvas) -> None:
    # Later shapes overlap earlier ones, so that no seam shows between them.
    c.field("#1eb53a")
    c.poly("#00a3dd", 1, 0.1661, 1, 1, 0.1796, 1)
    c.poly("#fcd116", 0.7349, 0, 1, 0, 1, 0.2435, 0.2633, 1, 0, 1, 0, 0.7549)
    c.poly(BLACK, 0.8186, 0, 1, 0, 1, 0.1661, 0.1796, 1, 0, 1, 0, 0.8322)


@flag("ua")
def draw_ua(c: Canvas) -> None:
    c.hs(["#0057b7", "#ffd700"])


@flag("us")
def draw_us(c: Canvas) -> None:
    b = c.hs(alternate(13, "#b22234", WHITE))
    c.rect_px(c.left, c.top, snap_in(c.left, c.width, c.x(0.5)), b[7], "#3c3b6e")
    c.stretch(els(3))


@flag("uz")
def draw_uz(c: Canvas) -> None:
    c.hs(["#0099b5", "#ce1126", WHITE, "#ce1126", "#1eb53a"], 16, 3, 14, 3, 16)
    c.fit(els(4))


@flag("vn")
def draw_vn(c: Canvas) -> None:
    c.field("#da251d")
    c.star(0.5, 0.53, 0.3, 0, "#ffff00")


@flag("za")
def draw_za(c: Canvas) -> None:
    # Later shapes overlap earlier ones, so that no seam shows between them.
    c.field(WHITE)
    c.poly("#e03c31", 0.1806, 0, 1, 0, 1, 0.3269, 0.5278, 0.3269)
    c.poly("#001489", 0.1806, 1, 1, 1, 1, 0.6731, 0.5278, 0.6731)
    c.poly(
        "#007749",
        *(0, 0, 0.0972, 0, 0.5139, 0.4038, 1, 0.4038),
        *(1, 0.5962, 0.5139, 0.5962, 0.0972, 1, 0, 1),
    )
    c.poly("#ffb81c", 0, 0.1538, 0.375, 0.5, 0, 0.8462)
    c.poly(BLACK, 0, 0.2308, 0.2917, 0.5, 0, 0.7692)
