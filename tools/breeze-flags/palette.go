// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

package main

import (
	"math"
	"sort"
	"strconv"
)

// The Breeze palette: the colors of the stock Breeze color schemes
// (/usr/share/color-schemes/Breeze*.colors), which the colorful icons of the
// Breeze icon theme also use. Every flag color moves to one of them.
//
// White becomes Cardboard Gray, not Paper White: Breeze icons draw white
// surfaces, such as the paper of document icons, light gray with a lighter
// top edge.
var (
	breezeNeutrals = []string{
		"#eff0f1", // Cardboard Gray
		"#bdc3c7", // Alternate Gray
		"#7f8c8d", // Coastal Fog
		"#4d4d4d", // Icon Gray
		"#31363b", // Charcoal Gray
		"#232629", // Shade Black
	}
	breezeColors = []string{
		"#da4453", // Icon Red (negative text)
		"#e74c3c", // negative text (Breeze Classic)
		"#b03745", // negative text, darker variant
		"#f67400", // Beware Orange (neutral text)
		"#c65c00", // neutral text, darker variant
		"#fdbc4b", // Icon Yellow
		"#2ecc71", // positive text (Breeze Classic)
		"#27ae60", // Noble Fir (positive text)
		"#176839", // positive text, darker variant
		"#93cee9", // Hover Blue (Breeze Classic)
		"#3daee9", // Plasma Blue (focus, selection)
		"#1d99f3", // Icon Blue
		"#2980b9", // Abyss Blue (links)
		"#1e5774", // alternate selection background (Breeze Dark)
		"#9b59b6", // visited links
	}
)

type lab struct{ l, a, b float64 }

func hexRGB(hex string) (r, g, b float64) {
	v, _ := strconv.ParseUint(hex[1:], 16, 32)
	return float64(v>>16&0xff) / 255, float64(v>>8&0xff) / 255, float64(v&0xff) / 255
}

func linear(c float64) float64 {
	if c <= 0.04045 {
		return c / 12.92
	}
	return math.Pow((c+0.055)/1.055, 2.4)
}

// oklab converts an sRGB color to Björn Ottosson's Oklab.
func oklab(hex string) lab {
	r, g, b := hexRGB(hex)
	r, g, b = linear(r), linear(g), linear(b)
	l := math.Cbrt(0.4122214708*r + 0.5363325363*g + 0.0514459929*b)
	m := math.Cbrt(0.2119034982*r + 0.6806995451*g + 0.1073969566*b)
	s := math.Cbrt(0.0883024619*r + 0.2817188376*g + 0.6299787005*b)
	return lab{
		0.2104542553*l + 0.7936177850*m - 0.0040720468*s,
		1.9779984951*l - 2.4285922050*m + 0.4505937099*s,
		0.0259040371*l + 0.7827717662*m - 0.8086757660*s,
	}
}

func (c lab) chroma() float64 { return math.Hypot(c.a, c.b) }

// colorDistance weighs lightness half as much as hue and chroma, so that a
// dark blue becomes a darker or lighter blue rather than a gray.
func colorDistance(p, q lab) float64 {
	return math.Sqrt(0.25*(p.l-q.l)*(p.l-q.l) + (p.a-q.a)*(p.a-q.a) + (p.b-q.b)*(p.b-q.b))
}

// candidates returns the palette colors a color may move to: neutrals for
// grays, colors for anything else.
func candidates(c lab) []string {
	if c.chroma() < 0.04 {
		return breezeNeutrals
	}
	return breezeColors
}

// mapColors moves each of a flag's colors to the nearest palette color. The
// major colors (fields, stripes, plain shapes) get distinct palette colors,
// so that they stay apart; the minor ones (emblem details) may merge.
// pins force a color.
func mapColors(major, minor []string, pins map[string]string) map[string]string {
	out := map[string]string{}
	taken := map[string]bool{}
	for src, dst := range pins {
		out[src] = dst
		taken[dst] = true
	}
	type pair struct {
		src, dst string
		d        float64
	}
	var pairs []pair
	for _, c := range major {
		if _, ok := out[c]; ok {
			continue
		}
		for _, p := range candidates(oklab(c)) {
			pairs = append(pairs, pair{c, p, colorDistance(oklab(c), oklab(p))})
		}
	}
	sort.SliceStable(pairs, func(i, j int) bool { return pairs[i].d < pairs[j].d })
	for _, p := range pairs {
		if _, done := out[p.src]; !done && !taken[p.dst] {
			out[p.src] = p.dst
			taken[p.dst] = true
		}
	}
	for _, c := range append(append([]string(nil), major...), minor...) {
		if _, ok := out[c]; ok {
			continue
		}
		best, bestD := c, math.Inf(1)
		for _, p := range candidates(oklab(c)) {
			if d := colorDistance(oklab(c), oklab(p)); d < bestD {
				best, bestD = p, d
			}
		}
		out[c] = best
	}
	return out
}
