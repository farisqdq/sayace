"""Checks Ace, builds its installer, and gets a release ready.

    python build.py check      is it sound: it compiles, nothing secret is in it, and installed copies can run it
    python build.py exe        builds dist/ScreenAnswer.exe and dist/AceSetup.exe (needs bash, curl and Go)
    python build.py release    writes release/: the few small files that publish this commit

Only Python's standard library is used, and nothing here changes the source.
"""
import ast
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
APP = HERE / "screen_answer.pyw"
PAGE = HERE / "site" / "index.html"
# What the installed exe carries besides Python itself (site/wheels.txt). Installed copies download only the app's own
# file, so an import from anywhere else would stop every one of them from starting.
CARRIED = {"PIL", "google", "cryptography", "websockets", "certifi", "anyio", "pydantic", "requests"}
AT_START = {"PIL", "google"}  # of those, the ones the app may import before it has shown a window
SECRETS = {
    "a Google API key": r"AIza[0-9A-Za-z_\-]{30,}|\bAQ\.[0-9A-Za-z_\-]{30,}",
    "an API key": r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{24,}|\bAKIA[0-9A-Z]{16}\b|\bxox[abprs]-[A-Za-z0-9\-]{20,}",
    "a GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}",
    "a private key": r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----",
    "a Vercel token": r"\bvercel_blob_rw_[A-Za-z0-9_]{10,}|\bvc[pk]_[A-Za-z0-9]{20,}",
    "an email address": r"\b[A-Za-z0-9._%+\-]+@(?!(?:[a-z0-9\-]+\.)*(?:example\.(?:com|org)|x\.com|anthropic\.com)\b)[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.(?:com|net|org|io|app|edu|gov|me|co)\b",
}


def version():
    return re.search(r'^APP_VERSION = "([^"]+)"', APP.read_text(encoding="utf-8"), re.M).group(1)


def tracked():
    """The files that are, or are about to be, in the repository."""
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=HERE, capture_output=True)
    names = listed.stdout.decode("utf-8").split("\0") if listed.returncode == 0 else []
    return [HERE / name for name in names if name] or [path for path in HERE.rglob("*") if path.is_file() and ".git" not in path.parts]


def check():
    """Everything that can be known without running Ace. Returns the problems found, in words."""
    problems, source = [], APP.read_text(encoding="utf-8")
    for path in tracked():
        if path.suffix in (".py", ".pyw"):
            try:
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
            except (SyntaxError, ValueError) as error:
                problems.append(f"{path.relative_to(HERE)} does not compile: {error}")
    if "def main(" not in source:
        problems.append("screen_answer.pyw has no main(), so the launcher would refuse it")
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return problems
    given = {}
    for node in tree.body:  # one flat file: a name used twice silently breaks whatever used it first
        names = ([node.name] if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else
                 [part.id for target in node.targets for part in ast.walk(target)
                  if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store)] if isinstance(node, ast.Assign) else [])
        for name in names:
            grown = isinstance(node, ast.Assign) and name in {part.id for part in ast.walk(node.value) if isinstance(part, ast.Name)}
            if name in given and not grown:  # (NAME = NAME + ... only adds to it)
                problems.append(f"line {node.lineno} defines {name} again, which line {given[name]} already does")
            given.setdefault(name, node.lineno)
    top = set(tree.body)
    for node in ast.walk(tree):
        names = ([alias.name for alias in node.names] if isinstance(node, ast.Import) else
                 [node.module or ""] if isinstance(node, ast.ImportFrom) and not node.level else [])
        for name in {name.split(".")[0] for name in names if name}:
            if name in sys.stdlib_module_names or name in ("winreg", "winsound", "msvcrt", "_winapi"):
                continue
            if name not in CARRIED or node in top and name not in AT_START:
                problems.append(f"line {node.lineno} imports {name}, which installed copies "
                                + ("do not have" if name not in CARRIED else "may only load inside a function"))
    for path in tracked():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for what, pattern in SECRETS.items():
            for found in re.finditer(pattern, text):
                line = text.count("\n", 0, found.start()) + 1
                problems.append(f"{path.relative_to(HERE)} line {line} looks like it holds {what}")
    node = shutil.which("node")
    for path in [*(HERE / "portal" / "api").glob("*.js"), *(HERE / "portal" / "public").glob("*.js")] if node else []:
        done = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
        if done.returncode:
            problems.append(f"{path.relative_to(HERE)}: " + done.stderr.strip().split("\n")[0])
    return problems


def sums(work, names):
    (work / "sums.txt").write_text("".join(
        f"{hashlib.sha256((work / name).read_bytes()).hexdigest()}  {name}\n" for name in names), encoding="utf-8")


def exe():
    """Build the exe (a small Go program that carries Python, the libraries and the app) and the installer around it."""
    work, out = HERE / "site" / "work" / "build", HERE / "dist"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    out.mkdir(exist_ok=True)
    for name in ("build.sh", "wheels.txt", "index.html"):
        shutil.copy(HERE / "site" / name, work / name)
    for name in ("packer", "stub", "setup"):
        shutil.copytree(HERE / "site" / name, work / name)
    shutil.copy(HERE / "launcher.pyw", work / "launcher.pyw")
    shutil.copy(APP, work / "screen_answer.txt")
    sums(work, ["screen_answer.txt", "index.html"])
    subprocess.run(["bash", "build.sh"], cwd=work, check=True)
    shutil.copy(work / "public" / "ScreenAnswer.exe", out / "ScreenAnswer.exe")
    shutil.copy(work / "public" / "ScreenAnswer.exe", work / "setup" / "app.exe")
    import os
    subprocess.run(["go", "build", "-trimpath", "-ldflags", "-H windowsgui -s -w", "-o", str(out / "AceSetup.exe"), "."],
                   cwd=work / "setup", check=True, env={**os.environ, "GOOS": "windows", "GOARCH": "amd64", "GOFLAGS": "-mod=mod"})
    for path in (out / "ScreenAnswer.exe", out / "AceSetup.exe"):
        print(path.relative_to(HERE), f"{path.stat().st_size / 1e6:.1f} MB")


def release():
    """The files a deployment of this commit needs. The deployment downloads the app and the page from the commit and
    publishes them only when their fingerprints match the ones written here; otherwise what is live stays."""
    def git(*words):
        return subprocess.run(["git", *words], cwd=HERE, check=True, capture_output=True).stdout
    if git("status", "--porcelain", "--", "screen_answer.pyw", "site", "portal"):
        raise SystemExit("Commit screen_answer.pyw, site/ and portal/ first: a release is always a commit.")
    commit, out = git("rev-parse", "HEAD").decode().strip(), HERE / "release"
    if not git("branch", "-r", "--contains", commit).strip():
        raise SystemExit("Push first: the release is downloaded from the commit on GitHub.")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    lines = "".join(f"{hashlib.sha256(git('show', f'{commit}:{path}')).hexdigest()}  {name}\n"
                    for name, path in (("screen_answer.txt", "screen_answer.pyw"), ("index.html", "site/index.html")))
    (out / "sums.txt").write_text(lines, encoding="utf-8")
    (out / "build.sh").write_text((HERE / "site" / "release.sh").read_text(encoding="utf-8").replace("@COMMIT@", commit), encoding="utf-8")
    # the phone's site: the relay goes with the deployment itself, the page is downloaded from the commit
    page = out / "portal"
    (page / "api").mkdir(parents=True)
    names = [name for name in git("ls-tree", "-r", "--name-only", "HEAD", "portal/public").decode().split() if name]
    (page / "sums.txt").write_text("".join(f"{hashlib.sha256(git('show', f'{commit}:{name}')).hexdigest()}  {name[7:]}\n"
                                           for name in names), encoding="utf-8")
    served = [name[7:] for name in git("ls-tree", "-r", "--name-only", "HEAD", "portal/api").decode().split()]
    sums = "\n".join(f"{hashlib.sha256(git('show', f'{commit}:portal/{name}')).hexdigest()}  {name}" for name in served)
    (page / "build.sh").write_text((HERE / "portal" / "release.sh").read_text(encoding="utf-8")
                                   .replace("@COMMIT@", commit).replace("@API@", sums), encoding="utf-8")
    for name in ["package.json"] + served:
        (page / name).write_bytes(git("show", f"{commit}:portal/{name}"))
    setup = json.loads(git("show", f"{commit}:portal/vercel.json"))
    setup["buildCommand"] = "bash build.sh"
    (page / "vercel.json").write_text(json.dumps(setup, indent=1), encoding="utf-8")
    print(f"release/ is ready: Ace {version()}, commit {commit[:12]}\n{lines}", end="")


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else "check"
    if job not in ("check", "exe", "release"):
        raise SystemExit(__doc__)
    found = check()
    for problem in found:
        print("PROBLEM:", problem)
    if found:
        raise SystemExit(f"{len(found)} to fix first.")
    print(f"Ace {version()} is sound.")
    if job != "check":
        {"exe": exe, "release": release}[job]()
