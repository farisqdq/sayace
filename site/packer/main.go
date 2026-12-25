// Packs the portable Python tree and the wheels into one zip for the stub exe.
// Usage: go run packer/main.go <runtime dir> <wheels dir> <out.zip> <version.txt>
package main

import (
	"archive/zip"
	"crypto/sha256"
	"encoding/hex"
	"io"
	"io/fs"
	"log"
	"os"
	"path/filepath"
	"strings"
)

func main() {
	rt, wheels, outPath, versionPath := os.Args[1], os.Args[2], os.Args[3], os.Args[4]
	out, err := os.Create(outPath)
	check(err)
	hash := sha256.New()
	zw := zip.NewWriter(io.MultiWriter(out, hash))
	seen := map[string]bool{}
	add := func(name string, r io.Reader) {
		if seen[name] {
			return
		}
		seen[name] = true
		w, err := zw.Create(name)
		check(err)
		_, err = io.Copy(w, r)
		check(err)
	}

	check(filepath.WalkDir(rt, func(path string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() || strings.Contains(path, "__pycache__") {
			return err
		}
		rel, _ := filepath.Rel(rt, path)
		f, err := os.Open(path)
		check(err)
		defer f.Close()
		add(filepath.ToSlash(rel), f)
		return nil
	}))

	files, err := filepath.Glob(filepath.Join(wheels, "*.whl"))
	check(err)
	if len(files) == 0 {
		log.Fatal("no wheels found")
	}
	for _, wheel := range files {
		zr, err := zip.OpenReader(wheel)
		check(err)
		for _, f := range zr.File {
			if f.FileInfo().IsDir() {
				continue
			}
			r, err := f.Open()
			check(err)
			add("python/Lib/site-packages/"+f.Name, r)
			r.Close()
		}
		zr.Close()
	}
	check(zw.Close())
	check(out.Close())
	check(os.WriteFile(versionPath, []byte(hex.EncodeToString(hash.Sum(nil))[:16]), 0o644))
}

func check(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
