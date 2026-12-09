// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

package main

import (
	"compress/gzip"
	"encoding/xml"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

type xmlAttr = xml.Attr

// node is an element of a source SVG file.
type node struct {
	name     string
	attrs    []xmlAttr
	children []*node
}

func (n *node) attr(name string) string {
	for _, a := range n.attrs {
		if a.Name.Local == name {
			return a.Value
		}
	}
	return ""
}

func (n *node) setAttr(name, value string) {
	for i, a := range n.attrs {
		if a.Name.Local == name {
			n.attrs[i].Value = value
			return
		}
	}
	n.attrs = append(n.attrs, xml.Attr{Name: xml.Name{Local: name}, Value: value})
}

func (n *node) floatAttr(name string) float64 {
	v, _ := strconv.ParseFloat(n.attr(name), 64)
	return v
}

// readSVG returns the top-level elements of a (gzipped) SVG file.
func readSVG(path string) ([]*node, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	var r io.Reader = f
	if filepath.Ext(path) == ".svgz" {
		gz, err := gzip.NewReader(f)
		if err != nil {
			return nil, err
		}
		defer gz.Close()
		r = gz
	}
	dec := xml.NewDecoder(r)
	var stack []*node
	var root *node
	for {
		tok, err := dec.Token()
		if err == io.EOF {
			break
		}
		if err != nil {
			return nil, fmt.Errorf("%s: %w", path, err)
		}
		switch t := tok.(type) {
		case xml.StartElement:
			n := &node{name: t.Name.Local, attrs: t.Copy().Attr}
			if len(stack) > 0 {
				p := stack[len(stack)-1]
				p.children = append(p.children, n)
			} else {
				root = n
			}
			stack = append(stack, n)
		case xml.EndElement:
			stack = stack[:len(stack)-1]
		}
	}
	if root == nil || root.name != "svg" {
		return nil, fmt.Errorf("%s: not an SVG file", path)
	}
	return root.children, nil
}

// namedColors covers the CSS color names that occur in the source files.
var namedColors = map[string]string{
	"navy":  "#000080",
	"red":   "#ff0000",
	"white": "#ffffff",
	"black": "#000000",
}

// normColor returns a color as lowercase #rrggbb, or "" for none or a reference.
func normColor(c string) string {
	c = strings.ToLower(strings.TrimSpace(c))
	if v, ok := namedColors[c]; ok {
		return v
	}
	if len(c) == 4 && c[0] == '#' {
		return "#" + strings.Repeat(c[1:2], 2) + strings.Repeat(c[2:3], 2) + strings.Repeat(c[3:4], 2)
	}
	if len(c) == 7 && c[0] == '#' {
		return c
	}
	return ""
}

// writeNode serializes an element, with its fill colors normalized and
// without attributes that have no effect on how Qt renders it.
func writeNode(b *strings.Builder, n *node) {
	b.WriteString("<" + n.name)
	for _, a := range n.attrs {
		v := a.Value
		switch a.Name.Local {
		case "clip-rule", "id":
			continue
		case "fill":
			if c := normColor(v); c != "" {
				v = c
			}
		case "d":
			v = absPath(v)
		}
		fmt.Fprintf(b, ` %s="%s"`, a.Name.Local, v)
	}
	if len(n.children) == 0 {
		b.WriteString("/>")
		return
	}
	b.WriteString(">")
	for _, c := range n.children {
		writeNode(b, c)
	}
	b.WriteString("</" + n.name + ">")
}

// absPath rewrites path data with absolute coordinates, so that subpaths can
// be taken out of it.
func absPath(d string) string {
	segs, err := parsePath(d)
	if err != nil {
		panic(err)
	}
	return formatPath(segs)
}

// nodeBox bounds an element in its own coordinates.
func nodeBox(n *node) box {
	b := emptyBox()
	switch n.name {
	case "path":
		segs, err := parsePath(n.attr("d"))
		if err != nil {
			panic(err)
		}
		b = pathBox(segs)
	case "circle":
		cx, cy, r := n.floatAttr("cx"), n.floatAttr("cy"), n.floatAttr("r")
		b = box{cx - r, cy - r, cx + r, cy + r}
	case "ellipse":
		cx, cy, rx, ry := n.floatAttr("cx"), n.floatAttr("cy"), n.floatAttr("rx"), n.floatAttr("ry")
		b = box{cx - rx, cy - ry, cx + rx, cy + ry}
	case "rect":
		x, y := n.floatAttr("x"), n.floatAttr("y")
		b = box{x, y, x + n.floatAttr("width"), y + n.floatAttr("height")}
	case "g":
		for _, c := range n.children {
			b.union(nodeBox(c))
		}
	default:
		panic(fmt.Errorf("unsupported element <%s>", n.name))
	}
	return b
}
