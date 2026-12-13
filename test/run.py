#!/usr/bin/env python3
"""Plays test/cases.txt through kanata's simulator, with no keyboard or permissions.

Each case is three lines: what it checks, the keys pressed, the keys the Mac
should get. The keys pressed are kanata's simulator language: d:a presses a, u:a
lets it go, t:50 waits 50 ms; keys have the names in keymap.kbd's defsrc (the
simulator's "rmet" is the Enter/Raise thumb). In the result +a is a pressed and
-a let go, by the simulator's own names. --show prints results and checks nothing.

The simulator is built from kanata's source the first time (a minute or two, and
needs Rust), into ~/Library/Caches/vortex-core-mac.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
KEYMAP = HERE.parent / "keymap.kbd"
VERSION = re.search(r"^KANATA_VERSION=(\S+)", (HERE.parent / "vortex").read_text(), re.M)[1]
SOURCE = pathlib.Path.home() / "Library/Caches/vortex-core-mac" / f"kanata-{VERSION}"
SIM = SOURCE / "target/release/kanata_simulated_input"


def build():
    if not shutil.which("cargo"):
        sys.exit("The simulator needs Rust (https://rustup.rs). GitHub runs these tests too, on each push.")
    if not SOURCE.exists():
        SOURCE.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", "-c", "advice.detachedHead=false", "--depth", "1", "-b", f"v{VERSION}",
                        "https://github.com/jtroo/kanata", str(SOURCE)], check=True)
    print("Building kanata's simulator...", flush=True)
    subprocess.run(["cargo", "build", "-q", "--release", "--manifest-path", "simulated_input/Cargo.toml"],
                   cwd=SOURCE, check=True)


def play(keys):
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write(f"t:500 {keys} t:600")
        f.flush()
        r = subprocess.run([str(SIM), "-c", str(KEYMAP), "-s", f.name],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout)
    if "config file is valid" not in out:
        sys.exit(out)
    got = re.findall(r"^out:([↓↑])(\S+)", out, re.M)
    return " ".join(("+" if way == "↓" else "-") + key for way, key in got)


def main():
    if not SIM.exists():
        build()
    if len(sys.argv) > 1 and sys.argv[1] != "--show":
        print(play(" ".join(sys.argv[1:])))
        return
    lines = [l.strip() for l in (HERE / "cases.txt").read_text().splitlines()]
    lines = [l for l in lines if l and not l.startswith("#")]
    failed = 0
    for what, keys, want in zip(lines[::3], lines[1::3], lines[2::3]):
        got = play(keys)
        if sys.argv[1:] == ["--show"]:
            print(f"{what}\n{keys}\n{got or 'nothing'}\n")
        elif got != ("" if want == "nothing" else want):
            failed += 1
            print(f"FAILED: {what}\n  pressed {keys}\n  wanted  {want}\n  got     {got or 'nothing'}")
    if sys.argv[1:] != ["--show"]:
        print(f"{len(lines) // 3 - failed} of {len(lines) // 3} right")
        sys.exit(bool(failed))


main()
