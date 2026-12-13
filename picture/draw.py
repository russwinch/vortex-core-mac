#!/usr/bin/env python3
"""Draws keymap.kbd to picture/keymap.svg, with keymap-drawer (./vortex draw)."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
DRAWER = "keymap-drawer==0.23.0"

# How wide each key is, left to right. The silent ones, which keymap.kbd can't
# have, are named here; the rest are its defsrc keys in order.
ROWS = [
    [1] * 13,
    [1.25] + [1] * 10 + [1.75],
    [1.75] + [1] * 9 + [1.25, "Fn1"],
    [1.25, 1, 1, "Fn", 1.75, 2.75, 1, 1, "Pn", 1.25],
]
SILENT = {"Fn": 1, "Pn": 1, "Fn1": 1}
# Bottom row keys that send the same as one further up: column, place in defsrc
SAME = {0: 0, 4: 12}  # bottom left is Esc, the left space Backspace

KEYS = {
    "lctl": "⌃", "rctl": "⌃", "lalt": "⌥", "ralt": "⌥", "lmet": "⌘", "rmet": "⌘", "lsft": "⇧", "rsft": "⇧",
    "bspc": "⌫", "del": "⌦", "ret": "⏎", "spc": "␣", "tab": "⇥", "esc": "Esc", "grv": "`",
    "left": "←", "rght": "→", "up": "↑", "down": "↓", "home": "Home", "end": "End", "pgup": "PgUp", "pgdn": "PgDn",
    "prev": "⏮", "pp": "⏯", "next": "⏭", "mute": "Mute", "vold": "Vol −", "volu": "Vol +", "XX": "",
}
SHIFTED = dict(zip("1 2 3 4 5 6 7 8 9 0 - = [ ] \\ ; ' , . / grv".split(), '! @ # $ % ^ & * ( ) _ + { } | : " < > ? ~'.split()))
NAMES = {  # shortcuts better known by what they do; any other is drawn as its keys
    "C-M-q": "Lock", "M-A-left": "Prev tab", "M-A-rght": "Next tab", "M-A-right": "Next tab",
    "C-left": "Desk ←", "C-right": "Desk →", "C-rght": "Desk →", "C-up": "Mission Ctrl", "C-down": "App windows",
    "M-S-3": "Screen shot", "M-C-S-4": "Snip area", "A-3": "£", "M-spc": "Spot light",
    "@nap": "Next app", "@pap": "Prev app",
}
MODS = {"S": "⇧", "C": "⌃", "A": "⌥", "M": "⌘"}


def parse(text):
    """The file as nested lists."""
    stack = [[]]
    for token in re.findall(r'"[^"]*"|[()]|[^\s()"]+', re.sub(r";;.*", "", text)):
        if token == "(":
            stack.append([])
        elif token == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(token)
    return stack[0]


def layer_of(action):
    if isinstance(action, list):
        if action[0] in ("layer-while-held", "layer-toggle", "layer-switch"):
            return action[1].capitalize()
        return next(filter(None, map(layer_of, action[1:])), None)


def legend(key, aliases):
    if isinstance(key, list):
        if key[0] in ("t!", "template-expand"):  # the home-row mods: tap, hold
            return {"t": legend(key[2], aliases), "h": legend(key[3], aliases)}
        if key[0].startswith("tap-hold"):
            first = 1 if key[0].startswith("tap-hold-opposite-hand") else 2
            return {"t": legend(key[first + 1], aliases), "h": layer_of(key[first + 2]) or legend(key[first + 2], aliases)}
        return layer_of(key) or key[0]
    if key in NAMES:
        return NAMES[key]
    if key.startswith("@"):
        return legend(aliases[key[1:]], aliases) if key[1:] in aliases else key
    mods = re.match(r"(?:[SCAM]-)*", key)[0]
    base = key[len(mods):]
    if mods == "S-" and base in SHIFTED:
        return SHIFTED[base]
    return "".join(MODS[m] for m in mods[::2]) + KEYS.get(base, base.upper() if len(base) == 1 else base.capitalize())


def main():
    forms = parse((HERE.parent / "keymap.kbd").read_text())
    aliases = {}
    for form in forms:
        if form[0] == "defalias":
            aliases.update(zip(form[1::2], form[2::2]))
    layers = {form[1]: form[2:] for form in forms if form[0] == "deflayer"}
    base = next(iter(layers))

    place = []
    for y, row in enumerate(ROWS):
        x = 0
        for width in row:
            w = SILENT[width] if isinstance(width, str) else width
            place.append({"x": x, "y": y, "w": w})
            x += w

    drawn = {}
    for name, keys in layers.items():
        # what is held to be here
        held = {i for i, k in enumerate(layers[base])
                if k.startswith("@") and layer_of(aliases.get(k[1:])) == name.capitalize()}
        order = iter(range(len(keys)))
        rows = []
        for row in ROWS:
            rows.append([])
            for column, width in enumerate(row):
                if isinstance(width, str):
                    rows[-1].append({"t": width, "type": "ghost"})
                    continue
                i = SAME[column] if row is ROWS[3] and column in SAME else next(order)
                if i in held:
                    rows[-1].append({"type": "held"})
                elif keys[i] == "_":
                    rows[-1].append({"t": "▽", "type": "trans"})
                else:
                    rows[-1].append(legend(keys[i], aliases))
        drawn[name.capitalize()] = rows

    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        (folder / "layout.json").write_text(json.dumps({"layouts": {"LAYOUT": {"layout": place}}}))
        (folder / "keymap.yaml").write_text(json.dumps(  # YAML takes JSON
            {"layout": {"qmk_info_json": str(folder / "layout.json")}, "layers": drawn}))
        (folder / "config.yaml").write_text("draw_config: {key_h: 64, dark_mode: auto}\n")
        command = ["keymap"] if shutil.which("keymap") else ["uvx", "--from", DRAWER, "keymap"]
        if not shutil.which(command[0]):
            sys.exit(f"Needs uv (brew install uv) or pip install {DRAWER}. GitHub draws it too, on each push.")
        svg = subprocess.run([*command, "-c", str(folder / "config.yaml"), "draw", str(folder / "keymap.yaml")],
                             check=True, stdout=subprocess.PIPE, text=True,
                             env={**os.environ, "PYTHONWARNINGS": "ignore"}).stdout
    (HERE / "keymap.svg").write_text(svg)
    print("Drew picture/keymap.svg")


main()
