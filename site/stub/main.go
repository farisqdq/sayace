// ScreenAnswer.exe: unpacks the bundled Python runtime on first run, then starts the app.
package main

import (
	"archive/zip"
	"bytes"
	_ "embed"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"unsafe"
)

//go:embed runtime.zip
var runtimeZip []byte

//go:embed version.txt
var version string

func main() {
	if err := run(); err != nil {
		title, _ := syscall.UTF16PtrFromString("Ace")
		text, _ := syscall.UTF16PtrFromString("Ace could not start:\n\n" + err.Error())
		syscall.NewLazyDLL("user32.dll").NewProc("MessageBoxW").Call(
			0, uintptr(unsafe.Pointer(text)), uintptr(unsafe.Pointer(title)), 0x10)
		os.Exit(1)
	}
}

func run() error {
	base := filepath.Join(os.Getenv("LOCALAPPDATA"), "ScreenAnswer", "runtime")
	marker := filepath.Join(base, "version.txt")
	if have, _ := os.ReadFile(marker); string(have) != version {
		if err := os.RemoveAll(base); err != nil {
			return fmt.Errorf("is Ace already running? Quit it with Ctrl+Shift+Q and try again (%w)", err)
		}
		if err := unpack(base); err != nil {
			return err
		}
		if err := os.WriteFile(marker, []byte(version), 0o644); err != nil {
			return err
		}
	}
	// Run Python through a copy named "Ace.exe" so Task Manager shows that name.
	python := filepath.Join(base, "python", "pythonw.exe")
	branded := filepath.Join(base, "python", "Ace.exe")
	if _, err := os.Stat(branded); err == nil || brandedCopy(python, branded) == nil {
		python = branded
	}
	cmd := exec.Command(python, filepath.Join(base, "app", "launcher.pyw"))
	cmd.Dir = filepath.Join(base, "app")
	return cmd.Start()
}

func unpack(base string) error {
	zr, err := zip.NewReader(bytes.NewReader(runtimeZip), int64(len(runtimeZip)))
	if err != nil {
		return err
	}
	for _, f := range zr.File {
		target := filepath.Join(base, filepath.FromSlash(f.Name))
		if !strings.HasPrefix(target, base+string(os.PathSeparator)) {
			return fmt.Errorf("bad path in bundle: %s", f.Name)
		}
		if err := os.MkdirAll(filepath.Dir(target), 0o755); err != nil {
			return err
		}
		src, err := f.Open()
		if err != nil {
			return err
		}
		dst, err := os.Create(target)
		if err != nil {
			src.Close()
			return err
		}
		_, err = io.Copy(dst, src)
		src.Close()
		if cerr := dst.Close(); err == nil {
			err = cerr
		}
		if err != nil {
			return err
		}
	}
	return nil
}
