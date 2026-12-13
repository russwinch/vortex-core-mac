# CLAUDE.md

A Vortex Core's keymap, done on the Mac by kanata. `README.md` is for people:
how to install, change and apply it. Keep its tables in step with `keymap.kbd`.

## Changing the keymap

1. Edit `keymap.kbd`. Every `deflayer` has the same 42 keys as `defsrc`, in the
   same places; keep the columns lined up.
2. `./vortex test` plays `test/cases.txt` through kanata's simulator (no
   keyboard needed). If the change is meant to alter a case, alter the case;
   add one for a new hold or layer trick. One-off:
   `python3 test/run.py d:d t:100 d:l t:50 u:l u:d` prints what the Mac gets.
3. `./vortex apply` (no password) checks it and puts it on this Mac. Then ask
   the user to try it: how it feels can't be simulated.
4. `./vortex draw` redraws `picture/keymap.svg`; commit it with the keymap. A new
   shortcut can have a name in `NAMES` (`picture/draw.py`). The "Draw keymap"
   workflow redraws it if that was missed, and commits: `git pull --rebase`.
5. When they're happy, commit on `main` and push, titled with what changes on
   the keyboard ("Tab on Raise and Q"). The other Mac takes it with
   `./vortex update`. No pull requests.

The keymap it follows is `config/keymap.dtsi` in russwinch/zmk-config (a ZMK
keymap, its Mac layer). Nothing keeps the two in step: if asked to match the
splits, compare them key by key. Its `hml`/`hmr`, `ts` and Raise's `&lt` are
`hrm`, `sft` and `rai` here. Lower is on Backspace (`low`), not Esc, and there is
no Cmd on a thumb. Left out on purpose: its Windows and
Config layers.

## The keyboard

- **Never flash it**, with anything. Its chip is locked: the QMK port
  (pok3r-custom/qmk_pok3r) hard-faults on a locked chip, and getting it back
  takes opening it up. USB ID 04d9:0175, bootloader KB0175, Vortex's firmware
  V1.04.05, probably the kind programmed on the keyboard (Fn+D while plugging
  in showed no drive, but which key is Fn was in doubt).
- What its keys send, tested on 2026-12-13. Bottom row, left to right: Esc, left
  Alt, left Cmd, nothing, Backspace (left space), Space (right space), right
  Cmd, right Alt, nothing, right Ctrl. Row above, right of `.`: right Shift,
  nothing. Some of that was programmed into it earlier.
- The silent three are Fn, Pn and Fn1, handled inside the keyboard. No software
  on the Mac can see them. Fn is the one just left of the spaces; with H J K L it
  gives arrows, programmed into the keyboard, which is easily taken for Lower.
- Don't move Fn (hold Fn + left Shift, then the key to trade with): it works,
  but this keyboard forgets it when unplugged. That is why Lower is on the left
  space. The user decided to leave Fn alone.
- Bottom left and top left both send Esc, and the left space and top right both
  Backspace: the Mac can't tell either pair apart, so they always do the same.
- Keys can hold shortcuts programmed into the keyboard long ago, and kanata then
  remaps the pieces: top left, it seems, sent right Alt and `-` (a long dash), which came
  out as volume down and `-`. The user put Esc back on it. If a key does two odd
  things at once, suspect this. To reprogram one: Fn + right Ctrl (right space
  light blue), the key, what it should send, Pn, Fn + right Ctrl.
- Vortex's other firmware (MPC, the web layout editor) isn't an improvement: it
  fixes Fn just right of the spaces, which is Enter/Raise here, wipes the
  keyboard's own programming, and needs Windows.
- It has 4 layers of its own: Fn+M the default (no light under the left space),
  Fn+`,` Fn+`.` Fn+right Shift the programmable ones (red, green, blue). The user's is red. Holding
  Fn+R 5 seconds wipes the layer it is on, and both Alts all of them.
- It calls itself "USB-HID Keyboard", and so may other cheap keyboards, which
  would be remapped too (`macos-dev-names-include`).

## How it runs

- `vortex install` puts kanata (pinned version, checked by SHA-256) in
  `/Library/Application Support/vortex-core-mac` and three jobs in
  `/Library/LaunchDaemons`: the driver's helper, kanata, and `reload`, which
  restarts kanata when the installed keymap changes. That is how `apply` needs
  no password: only the keymap is the user's, the programs are root's. Use the
  kanata build without `cmd`, so a keymap can't run commands as root.
- kanata must be root: the driver takes keystrokes from no one else.
- macOS gives permissions to the program that started it all. kanata run from
  Terminal is refused unless Terminal has them too, whatever the list says
  about kanata; as a launchd job it counts as itself. So don't test with
  `sudo kanata`, use the installed job.
- The permissions go with that exact file. A new version, or the file moved,
  means removing the old entry from both lists and adding the new one; so
  kanata isn't Homebrew's, which would change under it.
- To move to a new kanata: change the versions and checksums at the top of
  `vortex` (its release notes say which driver), `./vortex test`, then
  `./vortex install` on each Mac.
- Only errors are logged (`/Library/Logs/vortex-core-mac.log`): kanata 1.12
  prints "virtual_hid_keyboard_ready true" every second on the Mac
  (jtroo/kanata#2109), so its normal output is thrown away.
- Don't give kanata `--port`: it would tell any program on the Mac which
  home-row keys are tapped.
- Known trouble: the keyboard can go unmapped after the Mac sleeps
  (jtroo/kanata#2094, #2240). `./vortex restart` mends it, with no password.

## The home-row mods

`tap-hold-opposite-hand-release` decides by the next key: other hand, the mod;
same hand, the letter. The thumbs aren't in `defhands`, so `unknown-hand hold`
covers them. The other three mods of the same hand are `neutral-keys` and
ignored, so mods stack: without that, Cmd+Shift+J typed "dfj".
