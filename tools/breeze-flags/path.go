// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

package main

import (
	"fmt"
	"math"
	"strconv"
	"strings"
)

// pathSeg is one segment of an SVG path in absolute coordinates. cmd is one
// of M, L, C, Q, A or Z; H, V, S and T are converted to L, C and Q.
type pathSeg struct {
	cmd  byte
	args []float64
}

type pathScanner struct {
	s string
	i int
}

func (p *pathScanner) skipSep() {
	for p.i < len(p.s) && strings.IndexByte(" \t\r\n,", p.s[p.i]) >= 0 {
		p.i++
	}
}

func isDigit(c byte) bool { return c >= '0' && c <= '9' }

func (p *pathScanner) num() float64 {
	p.skipSep()
	start := p.i
	if p.i < len(p.s) && (p.s[p.i] == '+' || p.s[p.i] == '-') {
		p.i++
	}
	dot := false
	for p.i < len(p.s) {
		c := p.s[p.i]
		if isDigit(c) {
			p.i++
		} else if c == '.' && !dot {
			dot = true
			p.i++
		} else {
			break
		}
	}
	if p.i < len(p.s) && (p.s[p.i] == 'e' || p.s[p.i] == 'E') {
		j := p.i + 1
		if j < len(p.s) && (p.s[j] == '+' || p.s[j] == '-') {
			j++
		}
		if j < len(p.s) && isDigit(p.s[j]) {
			p.i = j
			for p.i < len(p.s) && isDigit(p.s[p.i]) {
				p.i++
			}
		}
	}
	v, err := strconv.ParseFloat(p.s[start:p.i], 64)
	if err != nil {
		panic(fmt.Errorf("bad number at %d in path %q", start, p.s))
	}
	return v
}

// flag reads an arc flag, which may be written without a separator ("a1 1 0 01 1 1").
func (p *pathScanner) flag() float64 {
	p.skipSep()
	if p.i < len(p.s) && (p.s[p.i] == '0' || p.s[p.i] == '1') {
		p.i++
		return float64(p.s[p.i-1] - '0')
	}
	panic(fmt.Errorf("bad arc flag at %d in path %q", p.i, p.s))
}

// parsePath converts SVG path data to absolute segments.
func parsePath(d string) (segs []pathSeg, err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("%v", r)
		}
	}()
	p := &pathScanner{s: d}
	var cx, cy, sx, sy float64 // current point, subpath start
	var qx, qy float64         // last control point, for S and T
	var cmd, last byte
	for {
		p.skipSep()
		if p.i >= len(p.s) {
			break
		}
		if c := p.s[p.i]; strings.IndexByte("MmLlHhVvCcSsQqTtAaZz", c) >= 0 {
			cmd = c
			p.i++
		} else if cmd == 0 || cmd == 'Z' || cmd == 'z' {
			return nil, fmt.Errorf("unexpected %q at %d in path %q", c, p.i, d)
		}
		rel := cmd >= 'a'
		ox, oy := 0.0, 0.0
		if rel {
			ox, oy = cx, cy
		}
		switch cmd {
		case 'M', 'm':
			cx, cy = ox+p.num(), oy+p.num()
			sx, sy = cx, cy
			segs = append(segs, pathSeg{'M', []float64{cx, cy}})
			// Further coordinate pairs are implicit line-tos.
			if rel {
				cmd = 'l'
			} else {
				cmd = 'L'
			}
		case 'L', 'l':
			cx, cy = ox+p.num(), oy+p.num()
			segs = append(segs, pathSeg{'L', []float64{cx, cy}})
		case 'H', 'h':
			cx = ox + p.num()
			segs = append(segs, pathSeg{'L', []float64{cx, cy}})
		case 'V', 'v':
			cy = oy + p.num()
			segs = append(segs, pathSeg{'L', []float64{cx, cy}})
		case 'C', 'c':
			x1, y1, x2, y2 := ox+p.num(), oy+p.num(), ox+p.num(), oy+p.num()
			cx, cy = ox+p.num(), oy+p.num()
			qx, qy = x2, y2
			segs = append(segs, pathSeg{'C', []float64{x1, y1, x2, y2, cx, cy}})
		case 'S', 's':
			x1, y1 := cx, cy
			if last == 'C' {
				x1, y1 = 2*cx-qx, 2*cy-qy
			}
			x2, y2 := ox+p.num(), oy+p.num()
			cx, cy = ox+p.num(), oy+p.num()
			qx, qy = x2, y2
			segs = append(segs, pathSeg{'C', []float64{x1, y1, x2, y2, cx, cy}})
		case 'Q', 'q':
			qx, qy = ox+p.num(), oy+p.num()
			cx, cy = ox+p.num(), oy+p.num()
			segs = append(segs, pathSeg{'Q', []float64{qx, qy, cx, cy}})
		case 'T', 't':
			if last == 'Q' {
				qx, qy = 2*cx-qx, 2*cy-qy
			} else {
				qx, qy = cx, cy
			}
			cx, cy = ox+p.num(), oy+p.num()
			segs = append(segs, pathSeg{'Q', []float64{qx, qy, cx, cy}})
		case 'A', 'a':
			rx, ry, rot := p.num(), p.num(), p.num()
			large, sweep := p.flag(), p.flag()
			cx, cy = ox+p.num(), oy+p.num()
			segs = append(segs, pathSeg{'A', []float64{rx, ry, rot, large, sweep, cx, cy}})
		case 'Z', 'z':
			cx, cy = sx, sy
			segs = append(segs, pathSeg{'Z', nil})
		}
		last = segs[len(segs)-1].cmd
	}
	return segs, nil
}

// subpaths splits segments at each move-to.
func subpaths(segs []pathSeg) [][]pathSeg {
	var out [][]pathSeg
	for _, s := range segs {
		if s.cmd == 'M' || len(out) == 0 {
			out = append(out, nil)
		}
		out[len(out)-1] = append(out[len(out)-1], s)
	}
	return out
}

func formatPath(segs []pathSeg) string {
	var b strings.Builder
	for _, s := range segs {
		b.WriteByte(s.cmd)
		for i, a := range s.args {
			if i > 0 {
				b.WriteByte(' ')
			}
			b.WriteString(num(a))
		}
	}
	return b.String()
}

// transformPath scales path segments by (sx, sy), then moves them by (dx, dy).
func transformPath(segs []pathSeg, sx, sy, dx, dy float64) []pathSeg {
	out := make([]pathSeg, len(segs))
	for i, s := range segs {
		a := append([]float64(nil), s.args...)
		if s.cmd == 'A' {
			a[0], a[1] = a[0]*sx, a[1]*sy
			a[5], a[6] = a[5]*sx+dx, a[6]*sy+dy
		} else {
			for j := 0; j+1 < len(a); j += 2 {
				a[j], a[j+1] = a[j]*sx+dx, a[j+1]*sy+dy
			}
		}
		out[i] = pathSeg{s.cmd, a}
	}
	return out
}

// box is an axis-aligned bounding box.
type box struct{ x0, y0, x1, y1 float64 }

func emptyBox() box { return box{math.Inf(1), math.Inf(1), math.Inf(-1), math.Inf(-1)} }

func (b *box) add(x, y float64) {
	b.x0, b.y0 = math.Min(b.x0, x), math.Min(b.y0, y)
	b.x1, b.y1 = math.Max(b.x1, x), math.Max(b.y1, y)
}

func (b *box) union(o box) {
	if o.x0 <= o.x1 {
		b.add(o.x0, o.y0)
		b.add(o.x1, o.y1)
	}
}

func (b box) cx() float64 { return (b.x0 + b.x1) / 2 }
func (b box) cy() float64 { return (b.y0 + b.y1) / 2 }

// pathBox bounds the segments' end and control points, a close enough bound
// for placing emblems.
func pathBox(segs []pathSeg) box {
	b := emptyBox()
	for _, s := range segs {
		switch s.cmd {
		case 'A':
			b.add(s.args[5], s.args[6])
		default:
			for i := 0; i+1 < len(s.args); i += 2 {
				b.add(s.args[i], s.args[i+1])
			}
		}
	}
	return b
}

// num formats a coordinate compactly, with at most three decimals.
func num(v float64) string {
	v = math.Round(v*1000) / 1000
	if v == 0 {
		return "0"
	}
	return strconv.FormatFloat(v, 'f', -1, 64)
}
