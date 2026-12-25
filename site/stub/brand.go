package main

// Makes a copy of pythonw.exe called "Ace.exe" whose description and icon
// say Ace, so Task Manager lists the app under its own name instead of "Python".

import (
	"encoding/binary"
	"fmt"
	"io"
	"math"
	"os"
	"syscall"
	"unicode/utf16"
	"unsafe"
)

const (
	rtIcon, rtGroupIcon, rtVersion = 3, 14, 16
	langEnglishUS                  = 0x409
)

var iconSizes = []int{16, 24, 32, 48, 64}

// brandedCopy writes dst as a renamed, relabelled copy of src. On failure dst is removed.
func brandedCopy(src, dst string) (err error) {
	defer func() {
		if err != nil {
			os.Remove(dst)
		}
	}()
	if err = copyFile(src, dst); err != nil {
		return err
	}
	kernel32 := syscall.NewLazyDLL("kernel32.dll")
	path, _ := syscall.UTF16PtrFromString(dst)
	handle, _, callErr := kernel32.NewProc("BeginUpdateResourceW").Call(uintptr(unsafe.Pointer(path)), 0)
	if handle == 0 {
		return fmt.Errorf("BeginUpdateResource: %w", callErr)
	}
	update := kernel32.NewProc("UpdateResourceW")
	set := func(kind, id int, data []byte) bool {
		var p unsafe.Pointer
		if len(data) > 0 {
			p = unsafe.Pointer(&data[0])
		}
		ok, _, _ := update.Call(handle, uintptr(kind), uintptr(id), langEnglishUS, uintptr(p), uintptr(len(data)))
		return ok != 0
	}
	good := set(rtVersion, 1, versionInfo("Ace"))
	group := []byte{0, 0, 1, 0, byte(len(iconSizes)), 0}
	for i, size := range iconSizes {
		image := iconImage(size)
		good = good && set(rtIcon, i+1, image)
		entry := []byte{byte(size), byte(size), 0, 0, 1, 0, 32, 0, 0, 0, 0, 0, byte(i + 1), 0}
		binary.LittleEndian.PutUint32(entry[8:], uint32(len(image)))
		group = append(group, entry...)
	}
	good = good && set(rtGroupIcon, 1, group)
	for id := len(iconSizes) + 1; id <= 32; id++ {
		set(rtIcon, id, nil) // drop Python's leftover icon images; missing ids just fail
	}
	discard := uintptr(0)
	if !good {
		discard = 1
	}
	ok, _, callErr := kernel32.NewProc("EndUpdateResourceW").Call(handle, discard)
	if ok == 0 || !good {
		return fmt.Errorf("UpdateResource: %w", callErr)
	}
	return nil
}

func copyFile(src, dst string) error {
	in, err := os.Open(src)
	if err != nil {
		return err
	}
	defer in.Close()
	out, err := os.Create(dst)
	if err != nil {
		return err
	}
	if _, err = io.Copy(out, in); err != nil {
		out.Close()
		return err
	}
	return out.Close()
}

func utf16z(s string) []byte {
	b := []byte{}
	for _, unit := range append(utf16.Encode([]rune(s)), 0) {
		b = binary.LittleEndian.AppendUint16(b, unit)
	}
	return b
}

func pad4(b []byte) []byte {
	for len(b)%4 != 0 {
		b = append(b, 0)
	}
	return b
}

// verNode builds one block of a version resource: header, key, value, then child blocks.
func verNode(key string, isText bool, valueLen int, value []byte, children ...[]byte) []byte {
	b := append(make([]byte, 6), utf16z(key)...)
	b = append(pad4(b), value...)
	for _, child := range children {
		b = append(pad4(b), child...)
	}
	binary.LittleEndian.PutUint16(b[0:], uint16(len(b)))
	binary.LittleEndian.PutUint16(b[2:], uint16(valueLen))
	if isText {
		b[4] = 1
	}
	return b
}

func versionInfo(name string) []byte {
	fixed := []byte{}
	for _, v := range []uint32{0xFEEF04BD, 0x10000, 0x10000, 0, 0x10000, 0, 0x3F, 0, 0x40004, 1, 0, 0, 0} {
		fixed = binary.LittleEndian.AppendUint32(fixed, v)
	}
	text := func(key, value string) []byte {
		return verNode(key, true, len(utf16.Encode([]rune(value)))+1, utf16z(value))
	}
	table := verNode("040904b0", true, 0, nil,
		text("FileDescription", name), text("ProductName", name), text("InternalName", name),
		text("OriginalFilename", name+".exe"), text("FileVersion", "1.0"), text("ProductVersion", "1.0"))
	return verNode("VS_VERSION_INFO", false, len(fixed), fixed,
		verNode("StringFileInfo", true, 0, nil, table),
		verNode("VarFileInfo", true, 0, nil, verNode("Translation", false, 4, []byte{0x09, 0x04, 0xb0, 0x04})))
}

// iconImage draws the yellow tile with a question mark at one size, in the layout
// Windows expects inside an exe: a bitmap header, 32-bit pixels bottom-up, then a mask.
func iconImage(size int) []byte {
	b := make([]byte, 40)
	binary.LittleEndian.PutUint32(b[0:], 40)
	binary.LittleEndian.PutUint32(b[4:], uint32(size))
	binary.LittleEndian.PutUint32(b[8:], uint32(size*2))
	b[12], b[14] = 1, 32
	const sub = 4
	for y := size - 1; y >= 0; y-- {
		for x := 0; x < size; x++ {
			tile, mark := 0, 0
			for sy := 0; sy < sub; sy++ {
				for sx := 0; sx < sub; sx++ {
					u := (float64(x) + (float64(sx)+0.5)/sub) / float64(size)
					v := (float64(y) + (float64(sy)+0.5)/sub) / float64(size)
					if inTile(u, v) {
						tile++
						if inMark(u, v) {
							mark++
						}
					}
				}
			}
			if tile == 0 {
				b = append(b, 0, 0, 0, 0)
				continue
			}
			m := float64(mark) / float64(tile)
			mix := func(yellow, dark float64) byte { return byte(yellow*(1-m) + dark*m + 0.5) }
			b = append(b, mix(0x4e, 0x14), mix(0xc1, 0x14), mix(0xf2, 0x14), byte(tile*255/(sub*sub)))
		}
	}
	return append(b, make([]byte, (size+31)/32*4*size)...)
}

// inTile: a rounded square filling almost the whole icon.
func inTile(u, v float64) bool {
	const edge, radius = 0.03, 0.22
	du := math.Max(math.Max(edge+radius-u, u-(1-edge-radius)), 0)
	dv := math.Max(math.Max(edge+radius-v, v-(1-edge-radius)), 0)
	return u >= edge && u <= 1-edge && v >= edge && v <= 1-edge && du*du+dv*dv <= radius*radius
}

// inMark: the question mark, as a hook, a stem and a dot.
func inMark(u, v float64) bool {
	const half = 0.062
	dx, dy := u-0.5, v-0.37
	onRing := math.Abs(math.Hypot(dx, dy)-0.165) <= half
	hook := onRing && (dy <= 0 || dx >= 0)
	stem := math.Abs(u-0.5) <= half && v >= 0.50 && v <= 0.66
	dot := math.Hypot(u-0.5, v-0.81) <= 0.075
	return hook || stem || dot
}
