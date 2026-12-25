// Ace Setup: a per-user, click-through installer for Ace (no admin rights).
// Standard library + syscall only.
package main

import (
    "context"
    _ "embed"
    "errors"
    "fmt"
    "os"
    "os/exec"
    "path/filepath"
    "runtime"
    "strings"
    "syscall"
    "time"
    "unsafe"
)

//go:embed app.exe
var appExe []byte

const (
    appName    = "Ace"
    uninstKey  = `Software\Microsoft\Windows\CurrentVersion\Uninstall\Ace`
    runKeyPS   = `HKCU:\Software\Microsoft\Windows\CurrentVersion\Run`
    uninstKPS  = `HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Ace`
    idInstall  = 100 // custom TaskDialog button id (Install / Launch Ace)
    idCancel   = 2   // IDCANCEL: also what Esc / the title-bar X return
    hkcu       = 0x80000001
    keyWrite   = 0x20006
    regSZ      = 1
    regDWORD   = 4
    mbOKCancel = 0x1
    mbYesNo    = 0x4
    mbIconErr  = 0x10
    mbIconQ    = 0x20
    idYes      = 6
    idOK       = 1
)

var (
    user32   = syscall.NewLazyDLL("user32.dll")
    kernel32 = syscall.NewLazyDLL("kernel32.dll")
    advapi32 = syscall.NewLazyDLL("advapi32.dll")

    pMessageBox   = user32.NewProc("MessageBoxW")
    pCreateActCtx = kernel32.NewProc("CreateActCtxW")
    pActivateAct  = kernel32.NewProc("ActivateActCtx")
    pRegCreate    = advapi32.NewProc("RegCreateKeyExW")
    pRegSet       = advapi32.NewProc("RegSetValueExW")
    pRegClose     = advapi32.NewProc("RegCloseKey")
)

func utf16(s string) *uint16 { p, _ := syscall.UTF16PtrFromString(s); return p }

func messageBox(text, title string, flags uintptr) int {
    r, _, _ := pMessageBox.Call(0, uintptr(unsafe.Pointer(utf16(text))), uintptr(unsafe.Pointer(utf16(title))), flags)
    return int(r)
}

func fail(err error) {
    messageBox("Ace could not be installed.\n\n"+err.Error(), "Ace Setup", mbIconErr)
    os.Exit(1)
}

// ---- comctl32 v6 / TaskDialog -------------------------------------------

// enableVisualStyles activates comctl32 v6 without a manifest resource by
// activating the manifest stored as resource 124 inside shell32.dll. It must
// run before comctl32 is first loaded.
func enableVisualStyles() {
    sysDir := make([]uint16, 260)
    n, _, _ := kernel32.NewProc("GetSystemDirectoryW").Call(uintptr(unsafe.Pointer(&sysDir[0])), 260)
    if n == 0 {
        return
    }
    shell32 := syscall.UTF16ToString(sysDir[:n]) + `\shell32.dll`
    // ACTCTXW (64-bit natural alignment): size 56.
    var ctx struct {
        cbSize        uint32
        dwFlags       uint32
        lpSource      *uint16
        arch, langID  uint16
        _             uint32
        lpAsmDir      uintptr
        lpResourceNam uintptr
        lpAppName     uintptr
        hModule       uintptr
    }
    ctx.cbSize = uint32(unsafe.Sizeof(ctx))
    ctx.dwFlags = 0x8 // ACTCTX_FLAG_RESOURCE_NAME_VALID
    ctx.lpSource = utf16(shell32)
    ctx.lpResourceNam = 124 // MAKEINTRESOURCE(124)
    h, _, _ := pCreateActCtx.Call(uintptr(unsafe.Pointer(&ctx)))
    if h == ^uintptr(0) { // INVALID_HANDLE_VALUE
        return
    }
    var cookie uintptr
    pActivateAct.Call(h, uintptr(unsafe.Pointer(&cookie)))
}

// taskDialog shows a TaskDialog with a main instruction, content text, and a
// default custom button plus Cancel/Close. checkbox == nil means no checkbox.
// Returns the pressed button id; ok is false if TaskDialogIndirect is unusable.
//
// TASKDIALOGCONFIG and TASKDIALOG_BUTTON are declared under #pragma pack(1) in
// commctrl.h, so there is no padding at all: the struct is built as a byte
// buffer with explicit offsets (160 bytes on 64-bit; a button is 12 bytes).
func taskDialog(title, instruction, content, okText, cancelText string, checkbox *bool, checkText string) (id int, ok bool) {
    comctl := syscall.NewLazyDLL("comctl32.dll")
    proc := comctl.NewProc("TaskDialogIndirect")
    if comctl.Load() != nil || proc.Find() != nil {
        return 0, false
    }
    var keep []interface{} // keep UTF-16 buffers alive across the call
    str := func(s string) uintptr {
        p := utf16(s)
        keep = append(keep, p)
        return uintptr(unsafe.Pointer(p))
    }
    buf := make([]byte, 160)
    put32 := func(off int, v uint32) { *(*uint32)(unsafe.Pointer(&buf[off])) = v }
    put64 := func(off int, v uintptr) { *(*uintptr)(unsafe.Pointer(&buf[off])) = v }

    // Two custom buttons: {int id; PCWSTR text} packed = 12 bytes each.
    btns := make([]byte, 24)
    *(*int32)(unsafe.Pointer(&btns[0])) = idInstall
    *(*uintptr)(unsafe.Pointer(&btns[4])) = str(okText)
    *(*int32)(unsafe.Pointer(&btns[12])) = idCancel
    *(*uintptr)(unsafe.Pointer(&btns[16])) = str(cancelText)

    const (
        tdfAllowCancel  = 0x0008
        tdfChecked      = 0x0100 // TDF_VERIFICATION_FLAG_CHECKED
        tdfSizeToConent = 0x01000000
    )
    flags := uint32(tdfAllowCancel | tdfSizeToConent)
    if checkbox != nil && *checkbox {
        flags |= tdfChecked
    }
    put32(0, 160)         // cbSize
    put32(20, flags)      // dwFlags
    put64(28, str(title)) // pszWindowTitle
    put64(44, str(instruction))
    put64(52, str(content))
    put32(60, 2)                                 // cButtons
    put64(64, uintptr(unsafe.Pointer(&btns[0]))) // pButtons
    put32(72, idInstall)                         // nDefaultButton
    if checkbox != nil {
        put64(92, str(checkText)) // pszVerificationText
    }

    var button, radio int32
    var verified int32
    hr, _, _ := proc.Call(uintptr(unsafe.Pointer(&buf[0])), uintptr(unsafe.Pointer(&button)),
        uintptr(unsafe.Pointer(&radio)), uintptr(unsafe.Pointer(&verified)))
    runtime.KeepAlive(keep)
    runtime.KeepAlive(btns)
    if hr != 0 {
        return 0, false
    }
    if checkbox != nil {
        *checkbox = verified != 0
    }
    return int(button), true
}

// ---- installation ---------------------------------------------------------

func psQuote(s string) string { return "'" + strings.ReplaceAll(s, "'", "''") + "'" }

func runPowerShell(script string) error {
    ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()
    cmd := exec.CommandContext(ctx, "powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script)
    cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000} // CREATE_NO_WINDOW
    return cmd.Run()
}

func makeShortcut(lnk, target, dir string) error {
    os.MkdirAll(filepath.Dir(lnk), 0o755)
    return runPowerShell("$s=(New-Object -ComObject WScript.Shell).CreateShortcut(" + psQuote(lnk) + ");" +
        "$s.TargetPath=" + psQuote(target) + ";$s.WorkingDirectory=" + psQuote(dir) + ";" +
        "$s.IconLocation=" + psQuote(target+",0") + ";$s.Description='Ace';$s.Save()")
}

func setReg(key syscall.Handle, name string, typ uint32, data []byte) error {
    r, _, _ := pRegSet.Call(uintptr(key), uintptr(unsafe.Pointer(utf16(name))), 0, uintptr(typ),
        uintptr(unsafe.Pointer(&data[0])), uintptr(len(data)))
    if r != 0 {
        return fmt.Errorf("registry write %q failed (error %d)", name, r)
    }
    return nil
}

func regString(key syscall.Handle, name, val string) error {
    u := syscall.StringToUTF16(val) // includes terminating NUL
    b := make([]byte, len(u)*2)
    for i, c := range u {
        b[2*i], b[2*i+1] = byte(c), byte(c>>8)
    }
    return setReg(key, name, regSZ, b)
}

func regDword(key syscall.Handle, name string, v uint32) error {
    return setReg(key, name, regDWORD, []byte{byte(v), byte(v >> 8), byte(v >> 16), byte(v >> 24)})
}

func uninstallCommand(exeDir, startLnk, deskLnk, saDir string) string {
    e := " -ErrorAction SilentlyContinue"
    script := strings.Join([]string{
        "Stop-Process -Name 'Screen Answer','Ace' -Force" + e,
        "Start-Sleep -Milliseconds 800",
        "Remove-ItemProperty -Path " + psQuote(runKeyPS) + " -Name 'ScreenAnswer'" + e,
        "Remove-Item -LiteralPath " + psQuote(startLnk) + " -Force" + e,
        "Remove-Item -LiteralPath " + psQuote(deskLnk) + " -Force" + e,
        "Remove-Item -Path " + psQuote(uninstKPS) + " -Recurse -Force" + e,
        "Remove-Item -LiteralPath " + psQuote(saDir) + " -Recurse -Force" + e,
        "Remove-Item -LiteralPath " + psQuote(exeDir) + " -Recurse -Force" + e,
    }, "; ")
    return `powershell -NoProfile -WindowStyle Hidden -Command "` + script + `"`
}

func install(desktop bool) error {
    local, appdata, profile := os.Getenv("LOCALAPPDATA"), os.Getenv("APPDATA"), os.Getenv("USERPROFILE")
    if local == "" || appdata == "" || profile == "" {
        return errors.New("The LOCALAPPDATA, APPDATA or USERPROFILE folder is not set.")
    }
    dir := filepath.Join(local, "Programs", appName)
    exe := filepath.Join(dir, "Ace.exe")
    if err := os.MkdirAll(dir, 0o755); err != nil {
        return fmt.Errorf("Could not create %s:\n%v", dir, err)
    }
    // Write to a temp name, then rename over the old file.
    tmp := exe + ".tmp"
    if err := os.WriteFile(tmp, appExe, 0o755); err != nil {
        return fmt.Errorf("Could not write %s:\n%v", tmp, err)
    }
    if err := os.Rename(tmp, exe); err != nil {
        os.Remove(tmp)
        return fmt.Errorf("Could not replace %s. If Ace is running, quit it (right-click its tray icon) and run Setup again.\n\n%v", exe, err)
    }

    // Shortcuts are best effort: a failure here must not fail the install.
    menu := filepath.Join(appdata, "Microsoft", "Windows", "Start Menu", "Programs")
    os.Remove(filepath.Join(menu, "Screen Answer.lnk"))
    startLnk := filepath.Join(menu, "Ace.lnk")
    deskLnk := filepath.Join(profile, "Desktop", "Ace.lnk")
    makeShortcut(startLnk, exe, dir)
    if desktop {
        makeShortcut(deskLnk, exe, dir)
    }

    var key syscall.Handle
    name := utf16(uninstKey)
    r, _, _ := pRegCreate.Call(hkcu, uintptr(unsafe.Pointer(name)), 0, 0, 0, keyWrite, 0, uintptr(unsafe.Pointer(&key)), 0)
    if r != 0 {
        return fmt.Errorf("Could not create the uninstall registry entry (error %d).", r)
    }
    defer pRegClose.Call(uintptr(key))
    for _, kv := range [][2]string{
        {"DisplayName", "Ace"}, {"Publisher", "Ace"}, {"DisplayIcon", exe},
        {"InstallLocation", dir}, {"DisplayVersion", "1.0"},
        {"UninstallString", uninstallCommand(dir, startLnk, deskLnk, filepath.Join(local, "ScreenAnswer"))},
    } {
        if err := regString(key, kv[0], kv[1]); err != nil {
            return err
        }
    }
    for _, n := range []string{"NoModify", "NoRepair"} {
        if err := regDword(key, n, 1); err != nil {
            return err
        }
    }
    return nil
}

func launch() {
    exe := filepath.Join(os.Getenv("LOCALAPPDATA"), "Programs", appName, "Ace.exe")
    c := exec.Command(exe)
    c.Dir = filepath.Dir(exe)
    c.Start()
}

func main() {
    silent, noDesktop := false, false
    for _, a := range os.Args[1:] {
        switch strings.ToUpper(a) {
        case "/S":
            silent = true
        case "/NODESKTOP":
            noDesktop = true
        }
    }
    if silent {
        if err := install(!noDesktop); err != nil {
            os.Exit(1)
        }
        return
    }

    enableVisualStyles()
    const title = "Ace Setup"
    desktop := true
    id, ok := taskDialog(title, "Install Ace",
        "Ace is a voice assistant for your PC. Setup puts it on this PC and adds it to the Start menu.",
        "Install", "Cancel", &desktop, "Add a shortcut to the desktop")
    if !ok { // fallback: plain message boxes
        if messageBox("Ace is a voice assistant for your PC. Setup puts it on this PC and adds it to the Start menu.\n\nClick OK to install.", title, mbOKCancel|mbIconQ) != idOK {
            return
        }
        desktop = messageBox("Add a shortcut to the desktop?", title, mbYesNo|mbIconQ) == idYes
        id = idInstall
    }
    if id != idInstall {
        return // cancelled: nothing has been written
    }
    if err := install(desktop); err != nil {
        fail(err)
    }
    const done = "Say \"Ace\" or press Ctrl+Shift+J to talk to it. It opens by itself when Windows starts."
    id, ok = taskDialog(title, "Ace is installed", done, "Launch Ace", "Close", nil, "")
    if !ok {
        if messageBox("Ace is installed.\n\n"+done+"\n\nLaunch Ace now?", title, mbYesNo|mbIconQ) == idYes {
            id = idInstall
        }
    }
    if id == idInstall {
        launch()
    }
}
