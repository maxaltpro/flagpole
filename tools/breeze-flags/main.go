// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

// Command breeze-flags draws Flagpole's Breeze flag set: flags in the style of
// the stock Breeze icon theme, in its fixed icon sizes, written to
// package/contents/flags/breeze/<size>/<region code>.svgz.
//
// Plain flags are drawn here, on the pixel grid of each size. Emblems too
// detailed to draw here come from the Twemoji set in package/contents/flags/
// twemoji (fetched by tools/fetch-flags.sh). Colors move to the Breeze palette.
//
// Usage, from the repository root:
//
//	go -C tools/breeze-flags run .            # regenerate the set
//	go -C tools/breeze-flags run . -svg DIR   # write plain SVG files to DIR instead
//	go -C tools/breeze-flags run . -dump CODE # list a Twemoji flag's elements
package main

import (
	"bufio"
	"bytes"
	"compress/gzip"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

// sizes are the icon sizes generated; Flagpole picks the closest one.
var sizes = []int{16, 22, 32}

// twemojiVersion is the Twemoji release the element numbers in flags.go refer to.
const twemojiVersion = "17.0.3"

var twemojiDir string
var twemojiCache = map[string][]*node{}

func twemoji(code string) []*node {
	if n, ok := twemojiCache[code]; ok {
		return n
	}
	n, err := readSVG(filepath.Join(twemojiDir, code+".svgz"))
	if err != nil {
		panic(err)
	}
	twemojiCache[code] = n
	return n
}

func main() {
	root := flag.String("root", "../..", "repository root")
	svgDir := flag.String("svg", "", "write plain SVG files to this directory instead of the package")
	only := flag.String("only", "", "comma-separated region codes to draw (default: all)")
	dump := flag.String("dump", "", "list the elements of a Twemoji flag and exit")
	flag.Parse()

	flags := filepath.Join(*root, "package", "contents", "flags")
	twemojiDir = filepath.Join(flags, "twemoji")
	if *dump != "" {
		dumpTwemoji(*dump)
		return
	}
	credit, err := checkTwemoji()
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}

	codes := make([]string, 0, len(specs))
	for code := range specs {
		if *only == "" || strings.Contains(","+*only+",", ","+code+",") {
			codes = append(codes, code)
		}
	}
	sort.Strings(codes)
	missing := 0
	have, _ := filepath.Glob(filepath.Join(twemojiDir, "*.svgz"))
	for _, f := range have {
		if code := strings.TrimSuffix(filepath.Base(f), ".svgz"); specs[code].draw == nil {
			fmt.Fprintf(os.Stderr, "no Breeze flag for %s\n", code)
			missing++
		}
	}

	out := filepath.Join(flags, "breeze")
	dest := out + ".new"
	if *svgDir != "" {
		dest = *svgDir
	} else {
		os.RemoveAll(dest)
	}
	for _, code := range codes {
		for _, size := range sizes {
			c := newCanvas(code, size, specs[code].square)
			specs[code].draw(c)
			var err error
			if *svgDir != "" {
				err = writeFile(filepath.Join(dest, fmt.Sprintf("%d", size), code+".svg"), []byte(c.svg()), false)
			} else {
				err = writeFile(filepath.Join(dest, fmt.Sprintf("%d", size), code+".svgz"), []byte(c.svg()), true)
			}
			if err != nil {
				fmt.Fprintln(os.Stderr, err)
				os.Exit(1)
			}
		}
	}
	if *svgDir != "" {
		return
	}
	if err := writeFile(filepath.Join(dest, "LICENSE"), []byte(license(credit)), false); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if *only != "" || missing > 0 {
		fmt.Fprintf(os.Stderr, "partial set left in %s\n", dest)
		os.Exit(1)
	}
	if err := os.RemoveAll(out); err == nil {
		err = os.Rename(dest, out)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Printf("breeze: %d flags in %d sizes\n", len(codes), len(sizes))
}

// checkTwemoji makes sure the Twemoji set is the release flags.go was written
// against, since it picks Twemoji elements by number, and returns the license
// text that follows its credits.
func checkTwemoji() (string, error) {
	data, err := os.ReadFile(filepath.Join(twemojiDir, "LICENSE"))
	if err != nil {
		return "", err
	}
	text := string(data)
	if !strings.HasPrefix(text, "Twemoji "+twemojiVersion+",") {
		return "", fmt.Errorf("the Twemoji set is not release %s: check the element numbers in flags.go, then update twemojiVersion", twemojiVersion)
	}
	_, after, ok := strings.Cut(text, "\n-----\n")
	if !ok {
		return "", fmt.Errorf("no license text in the Twemoji set's LICENSE")
	}
	return strings.TrimLeft(after, "\n"), nil
}

func license(ccby string) string {
	return "Breeze flags, drawn for Flagpole by tools/breeze-flags\n" +
		"Copyright 2026 Maxim Altoukhov\n" +
		"Emblems adapted from Twemoji " + twemojiVersion + ", https://github.com/jdecked/twemoji\n" +
		"Copyright 2019 Twitter, Inc and other contributors\n" +
		"Copyright 2024 jdecked and other contributors\n" +
		"Licensed under CC-BY 4.0. Twemoji emblems are rescaled and recolored to the Breeze palette.\n" +
		"\n-----\n\n" + ccby
}

func writeFile(path string, data []byte, compress bool) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	if compress {
		var b bytes.Buffer
		gz, _ := gzip.NewWriterLevel(&b, gzip.BestCompression)
		gz.Write(data)
		if err := gz.Close(); err != nil {
			return err
		}
		data = b.Bytes()
	}
	return os.WriteFile(path, data, 0o644)
}

// dumpTwemoji lists a Twemoji flag's top-level elements, for writing flags.go.
func dumpTwemoji(code string) {
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	for i, n := range twemoji(code) {
		b := nodeBox(n)
		info := ""
		if n.name == "path" {
			if segs, err := parsePath(n.attr("d")); err == nil {
				info = fmt.Sprintf(" subpaths=%d", len(subpaths(segs)))
			}
		}
		fmt.Fprintf(w, "%2d %-7s fill=%-8s box=%5.1f,%5.1f-%5.1f,%5.1f%s\n",
			i, n.name, n.attr("fill"), b.x0, b.y0, b.x1, b.y1, info)
	}
}
