// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

package main

import (
	"fmt"
	"math"
	"regexp"
	"sort"
	"strings"
)

// flagSizes gives the flag's rectangle, in pixels, for each icon size: 3:2,
// with the margins of Breeze icons of that size, and with as many common
// stripe splits as possible (halves, thirds) landing on whole pixels.
var flagSizes = map[int][2]int{16: {15, 10}, 22: {18, 12}, 32: {27, 18}}

// Canvas draws one flag at one icon size. Drawing functions take positions
// relative to the flag (u across, v down, 0 to 1) and lengths relative to its
// height, and snap edges to whole pixels where they can.
type Canvas struct {
	code       string
	S          int
	X, Y, W, H float64
	body       []string
	pins       map[string]string
	major      map[string]bool // colors of fields, stripes and plain shapes

	// For a flag that is not a rectangle: its outline (path data in pixels)
	// and the extent of its bottom edge.
	outline            string
	bottomX0, bottomX1 float64
}

func newCanvas(code string, size int, square bool) *Canvas {
	wh := flagSizes[size]
	if square {
		wh[0] = wh[1]
	}
	return &Canvas{
		code:  code,
		S:     size,
		X:     float64((size - wh[0]) / 2),
		Y:     float64((size - wh[1]) / 2),
		W:     float64(wh[0]),
		H:     float64(wh[1]),
		pins:  map[string]string{},
		major: map[string]bool{},
	}
}

func (c *Canvas) x(u float64) float64 { return c.X + u*c.W }
func (c *Canvas) y(v float64) float64 { return c.Y + v*c.H }
func (c *Canvas) add(s string)        { c.body = append(c.body, s) }

// pin keeps a flag color from being mapped to the palette by distance.
func (c *Canvas) pin(src, dst string) { c.pins[src] = dst }

// snapIn rounds a position in [start, start+length] to a whole pixel,
// symmetrically around the middle, so that mirrored edges stay mirrored.
func snapIn(start, length, pos float64) float64 {
	rel := pos - start
	if rel > length/2 {
		return start + length - math.Round(length-rel)
	}
	return start + math.Round(rel)
}

// stripes splits [start, start+length] by ratios and returns the boundaries,
// on whole pixels if that keeps every stripe within 0.6 px or a quarter of its
// width, exact otherwise.
func stripes(start, length float64, ratios []float64) []float64 {
	n := len(ratios)
	total := 0.0
	for _, r := range ratios {
		total += r
	}
	ideal := make([]float64, n+1)
	ideal[0] = start
	cum := 0.0
	for i, r := range ratios {
		cum += r
		ideal[i+1] = start + cum/total*length
	}
	snap := make([]float64, n+1)
	for i, p := range ideal {
		snap[i] = snapIn(start, length, p)
	}
	height := func(i int) float64 { return snap[i+1] - snap[i] }
	// Give stripes that rounded away one pixel, taken from a neighbor: the
	// outer one, so that symmetric flags stay symmetric.
	for i := 0; i < n; i++ {
		if height(i) > 0 {
			continue
		}
		prev, next := -1.0, -1.0
		if i > 0 {
			prev = height(i - 1)
		}
		if i < n-1 {
			next = height(i + 1)
		}
		lower := ideal[i]+ideal[i+1] > 2*start+length
		switch {
		case lower && next >= 2 && next >= prev:
			snap[i+1]++
		case prev >= 2 && prev >= next:
			snap[i]--
		case next >= 2:
			snap[i+1]++
		default:
			return ideal
		}
	}
	for i := 0; i < n; i++ {
		want := ideal[i+1] - ideal[i]
		if dev := math.Abs(height(i) - want); dev > 0.6 && dev > 0.25*want {
			return ideal
		}
	}
	return snap
}

func equal(n int) []float64 {
	r := make([]float64, n)
	for i := range r {
		r[i] = 1
	}
	return r
}

// hs draws horizontal stripes, top to bottom, and returns their boundaries.
func (c *Canvas) hs(colors []string, ratios ...float64) []float64 {
	if ratios == nil {
		ratios = equal(len(colors))
	}
	b := stripes(c.Y, c.H, ratios)
	// Each stripe runs to the bottom edge, under the next one, so that
	// stripes off the pixel grid leave no seam between them.
	for i, col := range colors {
		c.rectPx(c.X, b[i], c.X+c.W, c.Y+c.H, col)
	}
	return b
}

// vs draws vertical stripes, hoist to fly, and returns their boundaries.
func (c *Canvas) vs(colors []string, ratios ...float64) []float64 {
	if ratios == nil {
		ratios = equal(len(colors))
	}
	b := stripes(c.X, c.W, ratios)
	for i, col := range colors {
		c.rectPx(b[i], c.Y, c.X+c.W, c.Y+c.H, col)
	}
	return b
}

func (c *Canvas) field(col string) { c.rectPx(c.X, c.Y, c.X+c.W, c.Y+c.H, col) }

func (c *Canvas) rectPx(x0, y0, x1, y1 float64, col string) {
	c.major[col] = true
	c.add(fmt.Sprintf(`<path fill="%s" d="M%s %sH%sV%sH%sZ"/>`, col, num(x0), num(y0), num(x1), num(y1), num(x0)))
}

// rect draws a rectangle with its edges snapped to whole pixels.
func (c *Canvas) rect(u0, v0, u1, v1 float64, col string) {
	x0, x1 := snapIn(c.X, c.W, c.x(u0)), snapIn(c.X, c.W, c.x(u1))
	y0, y1 := snapIn(c.Y, c.H, c.y(v0)), snapIn(c.Y, c.H, c.y(v1))
	if x1 <= x0 || y1 <= y0 {
		x0, y0, x1, y1 = c.x(u0), c.y(v0), c.x(u1), c.y(v1)
	}
	c.rectPx(x0, y0, x1, y1, col)
}

// snapWidth rounds a band's width to whole pixels. A band centered on the
// pixel grid gets an even width and one centered between two pixels an odd
// one, so that it stays centered.
func snapWidth(center, w float64) float64 {
	wi := math.Max(1, math.Round(w))
	if f := 2 * center; f == math.Round(f) && math.Mod(f-wi, 2) != 0 {
		if wi > 1 && w < wi {
			wi--
		} else {
			wi++
		}
	}
	return wi
}

// place positions a band of whole-pixel width wi around center, on whole
// pixels: centered if it can be, else half a pixel off.
func place(center, wi float64) (float64, float64) {
	a := math.Round(center - wi/2)
	return a, a + wi
}

// cross draws a cross through (cx, cy) in pixels across the box, with arms
// of width w and, if innerCol is set, a narrower cross of width wi inside it.
// The inner cross is at least 1 px wide and its border a whole pixel or
// more, so that both stay crisp even on a small canton.
func (c *Canvas) cross(clip box, cx, cy, w float64, col string, wi float64, innerCol string) {
	ow := snapWidth(cy, w)
	iw := 0.0
	if innerCol != "" {
		iw = math.Max(1, math.Round(wi))
		ow = iw + 2*math.Max(1, math.Round((w-wi)/2))
	}
	ay0, ay1 := place(cy, ow)
	ax0, ax1 := place(cx, ow)
	c.rectPx(ax0, clip.y0, ax1, clip.y1, col)
	c.rectPx(clip.x0, ay0, clip.x1, ay1, col)
	if innerCol == "" {
		return
	}
	ix0, ix1 := place((ax0+ax1)/2, iw)
	iy0, iy1 := place((ay0+ay1)/2, iw)
	c.rectPx(ix0, clip.y0, ix1, clip.y1, innerCol)
	c.rectPx(clip.x0, iy0, clip.x1, iy1, innerCol)
}

func (c *Canvas) flagBox() box { return box{c.X, c.Y, c.X + c.W, c.Y + c.H} }

// nordic draws a Nordic cross whose vertical arm is centered xH flag heights
// from the hoist, with arm width wH, and an optional inner cross.
func (c *Canvas) nordic(xH, wH float64, col string, innerWH float64, innerCol string) {
	c.cross(c.flagBox(), c.X+xH*c.H, c.Y+c.H/2, wH*c.H, col, innerWH*c.H, innerCol)
}

// poly draws a polygon given as u, v pairs, cut to the flag.
func (c *Canvas) poly(col string, uv ...float64) {
	pts := make([][2]float64, len(uv)/2)
	for i := range pts {
		pts[i] = [2]float64{c.x(uv[2*i]), c.y(uv[2*i+1])}
	}
	c.polyPx(col, c.flagBox(), pts)
}

func (c *Canvas) polyPx(col string, clip box, pts [][2]float64) {
	c.major[col] = true
	pts = clipPolygon(pts, clip)
	if len(pts) < 3 {
		return
	}
	var b strings.Builder
	for i, p := range pts {
		if i == 0 {
			b.WriteString("M")
		} else {
			b.WriteString("L")
		}
		b.WriteString(num(p[0]) + " " + num(p[1]))
	}
	c.add(fmt.Sprintf(`<path fill="%s" d="%sZ"/>`, col, b.String()))
}

// clipPolygon cuts a polygon to a box (Sutherland-Hodgman).
func clipPolygon(pts [][2]float64, b box) [][2]float64 {
	edges := []struct {
		inside func(p [2]float64) bool
		cut    func(p, q [2]float64) [2]float64
	}{
		{func(p [2]float64) bool { return p[0] >= b.x0 }, func(p, q [2]float64) [2]float64 { return lerpX(p, q, b.x0) }},
		{func(p [2]float64) bool { return p[0] <= b.x1 }, func(p, q [2]float64) [2]float64 { return lerpX(p, q, b.x1) }},
		{func(p [2]float64) bool { return p[1] >= b.y0 }, func(p, q [2]float64) [2]float64 { return lerpY(p, q, b.y0) }},
		{func(p [2]float64) bool { return p[1] <= b.y1 }, func(p, q [2]float64) [2]float64 { return lerpY(p, q, b.y1) }},
	}
	for _, e := range edges {
		var out [][2]float64
		for i, q := range pts {
			p := pts[(i+len(pts)-1)%len(pts)]
			switch {
			case e.inside(q) && e.inside(p):
				out = append(out, q)
			case e.inside(q):
				out = append(out, e.cut(p, q), q)
			case e.inside(p):
				out = append(out, e.cut(p, q))
			}
		}
		pts = out
		if len(pts) == 0 {
			break
		}
	}
	return pts
}

func lerpX(p, q [2]float64, x float64) [2]float64 {
	t := (x - p[0]) / (q[0] - p[0])
	return [2]float64{x, p[1] + t*(q[1]-p[1])}
}

func lerpY(p, q [2]float64, y float64) [2]float64 {
	t := (y - p[1]) / (q[1] - p[1])
	return [2]float64{p[0] + t*(q[0]-p[0]), y}
}

// band returns the strip between perpendicular offsets off0 and off1 from the
// line through a and b, long enough to be cut to any box around them.
func band(ax, ay, bx, by, off0, off1 float64) [][2]float64 {
	dx, dy := bx-ax, by-ay
	l := math.Hypot(dx, dy)
	ux, uy := dx/l, dy/l
	nx, ny := -uy, ux // to the left of a->b, i.e. down for a line going right
	ax, ay, bx, by = ax-ux*l, ay-uy*l, bx+ux*l, by+uy*l
	return [][2]float64{
		{ax + nx*off0, ay + ny*off0}, {bx + nx*off0, by + ny*off0},
		{bx + nx*off1, by + ny*off1}, {ax + nx*off1, ay + ny*off1},
	}
}

func (c *Canvas) disc(u, v, rH float64, col string) {
	c.major[col] = true
	c.add(fmt.Sprintf(`<circle fill="%s" cx="%s" cy="%s" r="%s"/>`, col, num(c.x(u)), num(c.y(v)), num(rH*c.H)))
}

// starPx draws a star with n points at (cx, cy) in pixels, outer radius r,
// inner radius r*inner, its first point rot degrees clockwise from straight up.
func (c *Canvas) starPx(n int, inner, cx, cy, r, rot float64, col string) {
	pts := make([][2]float64, 2*n)
	for k := range pts {
		a := (rot + float64(k)*180/float64(n)) * math.Pi / 180
		rad := r
		if k%2 == 1 {
			rad = r * inner
		}
		pts[k] = [2]float64{cx + rad*math.Sin(a), cy - rad*math.Cos(a)}
	}
	c.polyPx(col, c.flagBox(), pts)
}

// pentagram is the inner radius of a regular five-pointed star.
const pentagram = 0.381966

// star draws a five-pointed star at (u, v) with radius rH flag heights.
func (c *Canvas) star(u, v, rH, rot float64, col string) {
	c.starPx(5, pentagram, c.x(u), c.y(v), rH*c.H, rot, col)
}

// unionJack draws the Union Flag into the box (u0, v0)-(u1, v1).
func (c *Canvas) unionJack(u0, v0, u1, v1 float64) {
	const blue, red, white = "#012169", "#c8102e", "#ffffff"
	x0, y0, x1, y1 := c.x(u0), c.y(v0), c.x(u1), c.y(v1)
	h := y1 - y0
	xm, ym := (x0+x1)/2, (y0+y1)/2
	all := box{x0, y0, x1, y1}
	c.rectPx(x0, y0, x1, y1, blue)
	// Saint Andrew's and Saint Patrick's saltires, 6/30 and 2/30 of the height,
	// the red counterchanged: below the diagonal in the upper hoist quarter.
	sw, rw := 3.0/30*h, 2.0/30*h
	c.polyPx(white, all, band(x0, y0, x1, y1, -sw, sw))
	c.polyPx(white, all, band(x0, y1, x1, y0, -sw, sw))
	c.polyPx(red, box{x0, y0, xm, ym}, band(x0, y0, x1, y1, 0, rw))
	c.polyPx(red, box{xm, ym, x1, y1}, band(x0, y0, x1, y1, -rw, 0))
	c.polyPx(red, box{xm, y0, x1, ym}, band(x0, y1, x1, y0, -rw, 0))
	c.polyPx(red, box{x0, ym, xm, y1}, band(x0, y1, x1, y0, 0, rw))
	// Saint George's cross, 6/30 of the height, with its 2/30 white border.
	c.cross(all, xm, ym, 10.0/30*h, white, 6.0/30*h, red)
}

// sel picks a top-level element of the Twemoji flag; from > 0 keeps only its
// subpaths from that index on.
type sel struct{ i, from int }

func els(is ...int) []sel {
	s := make([]sel, len(is))
	for k, i := range is {
		s[k] = sel{i: i}
	}
	return s
}

func rng(a, b int) []sel {
	var s []sel
	for i := a; i <= b; i++ {
		s = append(s, sel{i: i})
	}
	return s
}

func tail(i, from int) sel { return sel{i, from} }

func (c *Canvas) twNodes(sels []sel) []*node {
	src := twemoji(c.code)
	var out []*node
	for _, s := range sels {
		if s.i >= len(src) {
			panic(fmt.Errorf("%s: Twemoji has no element %d", c.code, s.i))
		}
		n := *src[s.i]
		n.attrs = append([]xmlAttr(nil), n.attrs...)
		if n.attr("fill") == "" {
			n.setAttr("fill", "#000000")
		}
		if s.from > 0 {
			segs, err := parsePath(n.attr("d"))
			if err != nil {
				panic(err)
			}
			var keep []pathSeg
			for _, sp := range subpaths(segs)[s.from:] {
				keep = append(keep, sp...)
			}
			n.setAttr("d", formatPath(keep))
		}
		out = append(out, &n)
	}
	return out
}

func (c *Canvas) addNodes(nodes []*node, sx, sy, dx, dy float64) {
	var b strings.Builder
	fmt.Fprintf(&b, `<g transform="matrix(%s 0 0 %s %s %s)">`, num4(sx), num4(sy), num(dx), num(dy))
	for _, n := range nodes {
		writeNode(&b, n)
	}
	b.WriteString("</g>")
	c.add(b.String())
}

// stretch places Twemoji elements where they are on the Twemoji flag
// (36x26 at y 5), stretched to this flag's proportions.
func (c *Canvas) stretch(sels []sel) {
	c.addNodes(c.twNodes(sels), c.W/36, c.H/26, c.X, c.Y-5*c.H/26)
}

// fit places Twemoji elements at their size relative to the flag's height,
// unstretched, centered where they are centered on the Twemoji flag.
func (c *Canvas) fit(sels []sel) {
	nodes := c.twNodes(sels)
	b := emptyBox()
	for _, n := range nodes {
		b.union(nodeBox(n))
	}
	s := c.H / 26
	tx, ty := c.X+b.cx()/36*c.W, c.Y+(b.cy()-5)/26*c.H
	c.addNodes(nodes, s, s, tx-s*b.cx(), ty-s*b.cy())
}

// into places Twemoji elements so that the box src (in Twemoji coordinates)
// fills the box dst (in pixels).
func (c *Canvas) into(sels []sel, src, dst box) {
	sx := (dst.x1 - dst.x0) / (src.x1 - src.x0)
	sy := (dst.y1 - dst.y0) / (src.y1 - src.y0)
	c.addNodes(c.twNodes(sels), sx, sy, dst.x0-src.x0*sx, dst.y0-src.y0*sy)
}

// slant draws a band between the lines through (0, v0∓dv) and (1, v1∓dv).
func (c *Canvas) slant(v0, v1, dv float64, col string) {
	c.poly(col, 0, v0-dv, 1, v1-dv, 1, v1+dv, 0, v0+dv)
}

func num4(v float64) string {
	return strings.TrimRight(strings.TrimRight(fmt.Sprintf("%.4f", v), "0"), ".")
}

var fillRe = regexp.MustCompile(`fill="(#[0-9a-f]{6})"`)

// Lighting of Breeze colorful icons, as on the paper of the document icons:
// lighter at the top, a lighter top edge, and a 1 px hard shadow along the
// bottom edge.
const (
	lightTop     = 0.2 // white overlay at the top edge, fading out downwards
	highlightTop = 0.4 // white overlay of the top pixel row
	shadowBottom = 0.2 // black overlay of the bottom pixel row
)

// rectPath returns path data for a rectangle with corners of radius r.
func rectPath(x, y, w, h, r float64) string {
	if r = math.Min(r, math.Min(w, h)/2); r <= 0 {
		return fmt.Sprintf("M%s %sH%sV%sH%sZ", num(x), num(y), num(x+w), num(y+h), num(x))
	}
	arc := func(x, y float64) string { return fmt.Sprintf("A%s %s 0 0 1 %s %s", num(r), num(r), num(x), num(y)) }
	return fmt.Sprintf("M%s %sH%s", num(x+r), num(y), num(x+w-r)) + arc(x+w, y+r) +
		"V" + num(y+h-r) + arc(x+w-r, y+h) + "H" + num(x+r) + arc(x, y+h-r) +
		"V" + num(y+r) + arc(x+r, y) + "Z"
}

// svg returns the finished icon, its corners rounded to the given radius. The
// rounding is a mask, which Qt renders from Qt 6.7 on; older versions ignore
// it and show square corners.
func (c *Canvas) svg(radius float64) string {
	body := strings.Join(c.body, "")
	seen := map[string]bool{}
	var major, minor []string
	for _, m := range fillRe.FindAllStringSubmatch(body, -1) {
		if col := m[1]; !seen[col] {
			seen[col] = true
			if c.major[col] {
				major = append(major, col)
			} else {
				minor = append(minor, col)
			}
		}
	}
	sort.Strings(major)
	sort.Strings(minor)
	mapping := mapColors(major, minor, c.pins)
	body = fillRe.ReplaceAllStringFunc(body, func(s string) string {
		return `fill="` + mapping[s[6:13]] + `"`
	})

	shape := rectPath(c.X, c.Y, c.W, c.H, 0)
	bx0, bx1 := c.X, c.X+c.W
	if c.outline != "" {
		// A flag that is not a rectangle keeps its own corners.
		shape, bx0, bx1, radius = c.outline, c.bottomX0, c.bottomX1, 0
	}
	var b strings.Builder
	fmt.Fprintf(&b, `<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">`, c.S, c.S, c.S, c.S)
	fmt.Fprintf(&b, `<defs><linearGradient id="light" x1="0" y1="%s" x2="0" y2="%s" gradientUnits="userSpaceOnUse">`+
		`<stop offset="0" stop-color="#ffffff" stop-opacity="%s"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/>`+
		`</linearGradient>`, num(c.Y), num(c.Y+c.H), num(lightTop))
	if radius > 0 {
		fmt.Fprintf(&b, `<mask id="round" maskUnits="userSpaceOnUse" x="0" y="0" width="%d" height="%d">`+
			`<path fill="#ffffff" d="%s"/></mask>`, c.S, c.S, rectPath(c.X, c.Y, c.W, c.H, radius))
	}
	b.WriteString(`</defs>`)
	if radius > 0 {
		b.WriteString(`<g mask="url(#round)">`)
	}
	b.WriteString(body)
	fmt.Fprintf(&b, `<path fill="url(#light)" d="%s"/>`, shape)
	switch {
	case radius > 0:
		// The edges follow the rounded corners: the flag minus itself moved
		// down or up by a pixel, cut to the flag by the mask.
		fmt.Fprintf(&b, `<path fill="#ffffff" fill-opacity="%s" fill-rule="evenodd" d="%s%s"/>`,
			num(highlightTop), shape, rectPath(c.X, c.Y+1, c.W, c.H, radius))
		fmt.Fprintf(&b, `<path fill="#000000" fill-opacity="%s" fill-rule="evenodd" d="%s%s"/>`,
			num(shadowBottom), shape, rectPath(c.X, c.Y-1, c.W, c.H, radius))
		b.WriteString(`</g>`)
	case c.outline == "":
		fmt.Fprintf(&b, `<path fill="#ffffff" fill-opacity="%s" d="%s"/>`,
			num(highlightTop), rectPath(c.X, c.Y, c.W, 1, 0))
		fallthrough
	default:
		fmt.Fprintf(&b, `<path fill="#000000" fill-opacity="%s" d="%s"/>`,
			num(shadowBottom), rectPath(bx0, c.Y+c.H-1, bx1-bx0, 1, 0))
	}
	b.WriteString("</svg>\n")
	return b.String()
}
