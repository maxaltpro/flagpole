// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

package main

import "math"

// spec draws one flag. Colors are the flag's own; the canvas moves them to
// the Breeze palette. Twemoji elements are numbered as -dump lists them.
type spec struct {
	square bool
	draw   func(c *Canvas)
}

const (
	white = "#ffffff"
	black = "#000000"
)

// alternate returns n colors, a and b in turn.
func alternate(n int, a, b string) []string {
	out := make([]string, n)
	for i := range out {
		out[i] = a
		if i%2 == 1 {
			out[i] = b
		}
	}
	return out
}

var specs = map[string]spec{
	"af": {draw: func(c *Canvas) {
		c.vs([]string{black, "#d32011", "#007a36"})
		c.fit(rng(3, 13))
	}},
	"al": {draw: func(c *Canvas) {
		c.field("#e41e20")
		c.fit(rng(1, 2))
	}},
	"am": {draw: func(c *Canvas) { c.hs([]string{"#d90012", "#0033a0", "#f2a800"}) }},
	"at": {draw: func(c *Canvas) { c.hs([]string{"#c8102e", white, "#c8102e"}) }},
	"au": {draw: func(c *Canvas) {
		c.field("#012169")
		c.unionJack(0, 0, 0.5, 0.5)
		c.stretch(els(1))
	}},
	"az": {draw: func(c *Canvas) {
		c.hs([]string{"#00b5e2", "#ef3340", "#509e2f"})
		c.fit(els(2))
	}},
	"ba": {draw: func(c *Canvas) {
		c.field("#002395")
		c.poly("#fecb00", 11.0/36, 0, 28.0/36, 0, 28.0/36, 1)
		c.stretch(els(1))
	}},
	"bd": {draw: func(c *Canvas) {
		c.field("#006a4e")
		c.disc(0.45, 0.5, 1.0/3, "#f42a41")
	}},
	"be": {draw: func(c *Canvas) { c.vs([]string{black, "#fdda24", "#ef3340"}) }},
	"bg": {draw: func(c *Canvas) { c.hs([]string{white, "#00966e", "#d62612"}) }},
	"br": {draw: func(c *Canvas) {
		c.field("#009b3a")
		c.poly("#fedf00", 0.9091, 0.5, 0.5, 0.9278, 0.0909, 0.5, 0.5, 0.0721)
		c.fit(rng(2, 6))
	}},
	"bt": {draw: func(c *Canvas) {
		c.field("#ff4e12")
		c.poly("#ffd520", 0, 0, 1, 0, 0, 1)
		c.fit(els(2))
	}},
	"bw": {draw: func(c *Canvas) {
		c.hs([]string{"#75aadb", white, black, white, "#75aadb"}, 9, 1, 4, 1, 9)
	}},
	"by": {draw: func(c *Canvas) {
		c.hs([]string{"#c8313e", "#4aa657"}, 2, 1)
		c.rect(0, 0, 6.0/36, 1, white)
		c.stretch(els(3))
	}},
	"ca": {draw: func(c *Canvas) {
		c.vs([]string{"#d52b1e", white, "#d52b1e"}, 1, 2, 1)
		c.fit(els(2))
	}},
	"cd": {draw: func(c *Canvas) {
		c.field("#007fff")
		c.slant(0.9154, 0.0846, 0.1558, "#f7d618")
		c.slant(0.9154, 0.0846, 0.1038, "#ce1021")
		c.star(0.1825, 0.246, 0.2, 0, "#f7d618")
	}},
	"ch": {square: true, draw: func(c *Canvas) {
		c.field("#da291c")
		// Arms 6/32 of the height wide, the cross 20/32 across.
		cx, cy := c.X+c.W/2, c.Y+c.H/2
		w, l := snapWidth(cy, 6.0/32*c.H), snapWidth(cy, 20.0/32*c.H)
		x0, x1 := place(cx, l)
		y0, y1 := place(cy, w)
		c.rectPx(x0, y0, x1, y1, white)
		x0, x1 = place(cx, w)
		y0, y1 = place(cy, l)
		c.rectPx(x0, y0, x1, y1, white)
	}},
	"cm": {draw: func(c *Canvas) {
		c.vs([]string{"#007a5e", "#ce1126", "#fcd116"})
		c.star(0.5, 0.5, 0.15, 0, "#fcd116")
	}},
	"cn": {draw: func(c *Canvas) {
		const yellow = "#ffff00"
		c.field("#ee1c25")
		// On a 30x20 grid: the large star at (5, 5), radius 3; the small
		// ones radius 1, each pointing at the large one.
		bx, by := c.x(5.0/30), c.y(5.0/20)
		c.starPx(5, pentagram, bx, by, 3.0/20*c.H, 0, yellow)
		for _, p := range [][2]float64{{10, 2}, {12, 4}, {12, 7}, {10, 9}} {
			sx, sy := c.x(p[0]/30), c.y(p[1]/20)
			rot := math.Atan2(bx-sx, sy-by) * 180 / math.Pi
			c.starPx(5, pentagram, sx, sy, 1.0/20*c.H, rot, yellow)
		}
	}},
	"cz": {draw: func(c *Canvas) {
		c.hs([]string{white, "#d7141a"})
		c.poly("#11457e", 0, 0, 0.5, 0.5, 0, 1)
	}},
	"de": {draw: func(c *Canvas) { c.hs([]string{black, "#dd0000", "#ffce00"}) }},
	"dk": {draw: func(c *Canvas) {
		c.field("#c8102e")
		c.nordic(14.0/28, 4.0/28, white, 0, "")
	}},
	"dz": {draw: func(c *Canvas) {
		c.vs([]string{"#006233", white})
		c.fit(rng(2, 3))
	}},
	"ee": {draw: func(c *Canvas) { c.hs([]string{"#0072ce", black, white}) }},
	"eg": {draw: func(c *Canvas) {
		c.hs([]string{"#ce1126", white, black})
		c.fit(rng(3, 9))
	}},
	"es": {draw: func(c *Canvas) {
		c.hs([]string{"#aa151b", "#f1bf00", "#aa151b"}, 1, 2, 1)
		c.fit(rng(2, 8))
	}},
	"et": {draw: func(c *Canvas) {
		c.hs([]string{"#078930", "#fcdd09", "#da121a"})
		c.fit(rng(3, 4))
	}},
	"fi": {draw: func(c *Canvas) {
		c.field(white)
		c.nordic(6.5/11, 3.0/11, "#002f6c", 0, "")
	}},
	"fo": {draw: func(c *Canvas) {
		c.field(white)
		c.nordic(8.0/16, 4.0/16, "#0065bd", 2.0/16, "#ef303e")
	}},
	"fr": {draw: func(c *Canvas) { c.vs([]string{"#002654", white, "#ce1126"}) }},
	"gb": {draw: func(c *Canvas) { c.unionJack(0, 0, 1, 1) }},
	"ge": {draw: func(c *Canvas) {
		c.field(white)
		c.cross(c.flagBox(), c.X+c.W/2, c.Y+c.H/2, 0.2*c.H, "#ff0000", 0, "")
		for _, i := range []int{2, 4, 6, 8} {
			c.fit(els(i))
		}
	}},
	"gh": {draw: func(c *Canvas) {
		c.hs([]string{"#ce1126", "#fcd116", "#006b3f"})
		c.star(0.5, 0.52, 0.17, 0, black)
	}},
	"gn": {draw: func(c *Canvas) { c.vs([]string{"#ce1126", "#fcd116", "#009460"}) }},
	"gr": {draw: func(c *Canvas) {
		const blue = "#0d5eaf"
		b := c.hs(alternate(9, blue, white))
		// A square canton five stripes high, with a cross one stripe wide.
		side := b[5] - c.Y
		c.rectPx(c.X, c.Y, c.X+side, b[5], blue)
		c.rectPx(c.X, b[2], c.X+side, b[3], white)
		w := b[3] - b[2]
		c.rectPx(c.X+(side-w)/2, c.Y, c.X+(side+w)/2, b[5], white)
	}},
	"hr": {draw: func(c *Canvas) {
		c.hs([]string{"#ff0000", white, "#171796"})
		c.fit(rng(3, 6))
	}},
	"hu": {draw: func(c *Canvas) { c.hs([]string{"#ce2939", white, "#477050"}) }},
	"id": {draw: func(c *Canvas) { c.hs([]string{"#ce1126", white}) }},
	"ie": {draw: func(c *Canvas) { c.vs([]string{"#169b62", white, "#ff883e"}) }},
	"il": {draw: func(c *Canvas) {
		const blue = "#0038b8"
		c.field(white)
		c.rect(0, 15.0/160, 1, 40.0/160, blue)
		c.rect(0, 120.0/160, 1, 145.0/160, blue)
		c.fit([]sel{tail(5, 1)})
	}},
	"in": {draw: func(c *Canvas) {
		c.hs([]string{"#ff9933", white, "#138808"})
		c.fit(rng(3, 6))
	}},
	"iq": {draw: func(c *Canvas) {
		c.hs([]string{"#ce1126", white, black})
		c.fit(els(3))
	}},
	"ir": {draw: func(c *Canvas) {
		// Twemoji's light lines stand for the bands of script along the white stripe.
		c.hs([]string{"#239f40", "#7bc58c", white, "#e96667", "#da0000"}, 7, 1, 10, 1, 7)
		c.fit(els(4))
	}},
	"is": {draw: func(c *Canvas) {
		c.field("#02529c")
		c.nordic(9.0/18, 4.0/18, white, 2.0/18, "#dc1e35")
	}},
	"it": {draw: func(c *Canvas) { c.vs([]string{"#009246", white, "#ce2b37"}) }},
	"jp": {draw: func(c *Canvas) {
		c.field(white)
		c.disc(0.5, 0.5, 0.3, "#bc002d")
	}},
	"ke": {draw: func(c *Canvas) {
		c.hs([]string{black, white, "#bb0000", white, "#006600"}, 6, 1, 4, 1, 6)
		c.fit(rng(4, 10))
	}},
	"kg": {draw: func(c *Canvas) {
		c.field("#e8112d")
		c.fit(rng(1, 3))
	}},
	"kh": {draw: func(c *Canvas) {
		c.hs([]string{"#032ea1", "#e00025", "#032ea1"}, 1, 2, 1)
		c.fit(rng(2, 3))
	}},
	"kr": {draw: func(c *Canvas) {
		c.field(white)
		c.fit(rng(1, 3))
	}},
	"kz": {draw: func(c *Canvas) {
		c.field("#00afca")
		c.fit(rng(1, 2))
		c.fit(els(3))
	}},
	"la": {draw: func(c *Canvas) {
		c.hs([]string{"#ce1126", "#002868", "#ce1126"}, 1, 2, 1)
		c.disc(0.5, 0.5, 0.2, white)
	}},
	"lk": {draw: func(c *Canvas) {
		// A one-pixel yellow border and divider, so they stay visible.
		c.pin("#00534e", "#176839") // teal, nearer the blues than the greens
		c.field("#ffbe29")
		g := math.Round(4.0 / 36 * c.W)
		x, y0, y1 := c.X+1, c.Y+1, c.Y+c.H-1
		c.rectPx(x, y0, x+g, y1, "#00534e")
		c.rectPx(x+g, y0, x+2*g, y1, "#eb7400")
		c.rectPx(x+2*g+1, y0, c.X+c.W-1, y1, "#8d153a")
		c.into(els(4), box{10, 6, 35, 30}, box{x + 2*g + 1, y0, c.X + c.W - 1, y1})
	}},
	"lt": {draw: func(c *Canvas) { c.hs([]string{"#fdb913", "#006a44", "#c1272d"}) }},
	"lv": {draw: func(c *Canvas) { c.hs([]string{"#9e3039", white, "#9e3039"}, 2, 1, 2) }},
	"ma": {draw: func(c *Canvas) {
		c.field("#c1272d")
		c.fit(els(1))
	}},
	"md": {draw: func(c *Canvas) {
		c.vs([]string{"#0046ae", "#ffd200", "#cc092f"})
		c.fit(rng(3, 10))
	}},
	"me": {draw: func(c *Canvas) {
		c.field("#d4af3a")
		b := math.Max(1, math.Round(0.05*c.H))
		c.rectPx(c.X+b, c.Y+b, c.X+c.W-b, c.Y+c.H-b, "#c40308")
		c.fit(rng(2, 7))
	}},
	"mk": {draw: func(c *Canvas) {
		const red, yellow = "#d20000", "#ffe600"
		c.field(red)
		// Rays from the center to the edges, as on the Twemoji flag.
		for _, r := range [][4]float64{
			{1, 0.4038, 1, 0.5962}, {0, 0.4038, 0, 0.5962},
			{0.4444, 0, 0.5556, 0}, {0.4444, 1, 0.5556, 1},
			{0.8472, 0, 1, 0}, {0, 0, 0.1528, 0}, {0.8472, 1, 1, 1}, {0, 1, 0.1528, 1},
		} {
			c.poly(yellow, 0.5, 0.5, r[0], r[1], r[2], r[3])
		}
		c.disc(0.5, 0.5, 4.38/26, red)
		c.disc(0.5, 0.5, 3.357/26, yellow)
	}},
	"ml": {draw: func(c *Canvas) { c.vs([]string{"#14b53a", "#fcd116", "#ce1126"}) }},
	"mm": {draw: func(c *Canvas) {
		c.hs([]string{"#fecb00", "#34b233", "#ea2839"})
		c.star(0.5, 0.55, 0.44, 0, white)
	}},
	"mn": {draw: func(c *Canvas) {
		c.vs([]string{"#c4272f", "#015197", "#c4272f"})
		c.fit(els(2))
	}},
	"mt": {draw: func(c *Canvas) {
		c.vs([]string{white, "#cf142b"})
		c.fit(rng(2, 10))
	}},
	"mv": {draw: func(c *Canvas) {
		c.field("#d21034")
		m := 0.25 * c.H / c.W
		c.rect(m, 0.25, 1-m, 0.75, "#007e3a")
		c.fit(els(2))
	}},
	"my": {draw: func(c *Canvas) {
		b := c.hs(alternate(14, "#cc0001", white))
		c.rectPx(c.X, c.Y, snapIn(c.X, c.W, c.x(0.5)), b[8], "#010066")
		c.fit(rng(3, 4))
	}},
	"ng": {draw: func(c *Canvas) { c.vs([]string{"#008751", white, "#008751"}) }},
	"nl": {draw: func(c *Canvas) { c.hs([]string{"#ae1c28", white, "#21468b"}) }},
	"no": {draw: func(c *Canvas) {
		c.field("#ba0c2f")
		c.nordic(8.0/16, 4.0/16, white, 2.0/16, "#00205b")
	}},
	"np": {draw: func(c *Canvas) {
		// The two pennants, unstretched, the hoist on a pixel edge. The
		// lighting follows the outline instead of the flag's rectangle.
		const x0, x1 = 8.0, 27.796
		s := c.H / 26
		left := math.Round(c.X + (c.W-(x1-x0)*s)/2)
		dx, dy := left-x0*s, c.Y-5*s
		c.addNodes(c.twNodes(rng(0, 2)), s, s, dx, dy)
		segs, err := parsePath(twemoji("np")[0].attr("d"))
		if err != nil {
			panic(err)
		}
		c.outline = formatPath(transformPath(segs, s, s, dx, dy))
		c.bottomX0, c.bottomX1 = left, left+(x1-x0)*s
	}},
	"nz": {draw: func(c *Canvas) {
		c.field("#012169")
		c.unionJack(0, 0, 0.5, 0.5)
		c.stretch(rng(1, 8))
	}},
	"ph": {draw: func(c *Canvas) {
		c.hs([]string{"#0038a8", "#ce1126"})
		c.poly(white, 0, 0, 0.5286, 0.5, 0, 1)
		c.stretch(rng(3, 4))
	}},
	"pk": {draw: func(c *Canvas) {
		c.vs([]string{white, "#01411c"}, 1, 3)
		c.fit(rng(2, 3))
	}},
	"pl": {draw: func(c *Canvas) { c.hs([]string{white, "#dc143c"}) }},
	"pt": {draw: func(c *Canvas) {
		c.vs([]string{"#006600", "#ff0000"}, 2, 3)
		c.fit(rng(2, 7))
	}},
	"ro": {draw: func(c *Canvas) { c.vs([]string{"#002b7f", "#fcd116", "#ce1126"}) }},
	"rs": {draw: func(c *Canvas) {
		c.hs([]string{"#c6363c", "#0c4076", white})
		c.fit(append([]sel{tail(2, 1)}, rng(3, 13)...))
	}},
	"ru": {draw: func(c *Canvas) { c.hs([]string{white, "#0039a6", "#d52b1e"}) }},
	"se": {draw: func(c *Canvas) {
		c.field("#006aa7")
		c.nordic(6.0/10, 2.0/10, "#fecc00", 0, "")
	}},
	"si": {draw: func(c *Canvas) {
		c.hs([]string{white, "#005da4", "#ed1c24"})
		c.fit(rng(3, 6))
	}},
	"sk": {draw: func(c *Canvas) {
		c.hs([]string{white, "#0b4ea2", "#ee1c25"})
		c.fit(rng(3, 6))
	}},
	"sn": {draw: func(c *Canvas) {
		c.vs([]string{"#00853f", "#fdef42", "#e31b23"})
		c.star(0.5, 0.52, 0.15, 0, "#00853f")
	}},
	"sy": {draw: func(c *Canvas) {
		c.hs([]string{"#007a3d", white, black})
		for _, u := range []float64{0.264, 0.5, 0.736} {
			c.star(u, 0.52, 0.12, 0, "#ce1126")
		}
	}},
	"tg": {draw: func(c *Canvas) {
		b := c.hs(alternate(5, "#006a4e", "#ffce00"))
		side := b[3] - c.Y
		c.rectPx(c.X, c.Y, c.X+side, b[3], "#d21034")
		c.starPx(5, pentagram, c.X+side/2, c.Y+side*0.53, side/3, 0, white)
	}},
	"th": {draw: func(c *Canvas) {
		c.hs([]string{"#a51931", white, "#2d2a4a", white, "#a51931"}, 1, 1, 2, 1, 1)
	}},
	"tj": {draw: func(c *Canvas) {
		c.hs([]string{"#cc0000", white, "#006600"}, 2, 3, 2)
		c.fit(els(3))
	}},
	"tm": {draw: func(c *Canvas) {
		c.field("#00843d")
		c.rect(4.0/36, 0, 11.0/36, 1, "#d22630")
		c.stretch(append(rng(2, 14), rng(17, 18)...))
		c.fit(rng(15, 16))
	}},
	"tr": {draw: func(c *Canvas) {
		c.field("#e30a17")
		c.fit(els(1))
	}},
	"tw": {draw: func(c *Canvas) {
		c.field("#fe0000")
		c.rect(0, 0, 0.5, 0.5, "#000095")
		c.fit([]sel{tail(1, 1), {i: 2}, {i: 3}})
	}},
	"tz": {draw: func(c *Canvas) {
		// Later shapes overlap earlier ones, so that no seam shows between them.
		c.field("#1eb53a")
		c.poly("#00a3dd", 1, 0.1661, 1, 1, 0.1796, 1)
		c.poly("#fcd116", 0.7349, 0, 1, 0, 1, 0.2435, 0.2633, 1, 0, 1, 0, 0.7549)
		c.poly(black, 0.8186, 0, 1, 0, 1, 0.1661, 0.1796, 1, 0, 1, 0, 0.8322)
	}},
	"ua": {draw: func(c *Canvas) { c.hs([]string{"#0057b7", "#ffd700"}) }},
	"us": {draw: func(c *Canvas) {
		b := c.hs(alternate(13, "#b22234", white))
		c.rectPx(c.X, c.Y, snapIn(c.X, c.W, c.x(0.5)), b[7], "#3c3b6e")
		c.stretch(els(3))
	}},
	"uz": {draw: func(c *Canvas) {
		c.hs([]string{"#0099b5", "#ce1126", white, "#ce1126", "#1eb53a"}, 16, 3, 14, 3, 16)
		c.fit(els(4))
	}},
	"vn": {draw: func(c *Canvas) {
		c.field("#da251d")
		c.star(0.5, 0.53, 0.3, 0, "#ffff00")
	}},
	"za": {draw: func(c *Canvas) {
		// Later shapes overlap earlier ones, so that no seam shows between them.
		c.field(white)
		c.poly("#e03c31", 0.1806, 0, 1, 0, 1, 0.3269, 0.5278, 0.3269)
		c.poly("#001489", 0.1806, 1, 1, 1, 1, 0.6731, 0.5278, 0.6731)
		c.poly("#007749", 0, 0, 0.0972, 0, 0.5139, 0.4038, 1, 0.4038, 1, 0.5962, 0.5139, 0.5962, 0.0972, 1, 0, 1)
		c.poly("#ffb81c", 0, 0.1538, 0.375, 0.5, 0, 0.8462)
		c.poly(black, 0, 0.2308, 0.2917, 0.5, 0, 0.7692)
	}},
}
