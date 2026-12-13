# Vortex Core on the Mac

Makes a Vortex Core (the 47-key one) type like my
[split keyboards](https://github.com/russwinch/zmk-config): home-row mods, and
layers on the thumbs. [kanata](https://github.com/jtroo/kanata) does it on the
Mac, and other keyboards are left alone. The keyboard itself has a small change to
its firmware, which isn't here, so that the Mac sees the keys beside the spaces.

![Every layer](picture/keymap.svg)

The small word or symbol is what a key does held. Red: the key held to be on
that layer. ▽: as on the first layer. Dashed: keys the Mac can't see.

## Set up a Mac

    git clone https://github.com/russwinch/vortex-core-mac.git
    cd vortex-core-mac
    ./vortex install

It asks for your password once, then opens the right page of System Settings
for each thing macOS wants you to allow, and waits until you have:

1. the **Karabiner driver**, in General > Login Items & Extensions > Driver Extensions
2. **kanata**, in Privacy & Security > Input Monitoring
3. **kanata**, in Privacy & Security > Accessibility (not the Accessibility in the sidebar)

If kanata isn't in a list, drag it there from the Finder window that opens. If
you stop part way, `./vortex allow` opens the lists again.
After that it starts with the Mac, with no password. On a company's Mac, ask
before installing: it reads and sends keystrokes.

Karabiner-Elements can't be installed as well.

## Change the keymap

All of it is in [`keymap.kbd`](keymap.kbd), with each layer laid out as on the
keyboard. No password is needed for any of these:

- **Edit and apply:** change `keymap.kbd`, then `./vortex apply`. A mistake in
  the file is pointed out and the old keymap stays on.
- **Try lots of things:** leave `./vortex watch` running, and each save is
  applied, in about 10 seconds.
- **Ask Claude:** run `claude` in this folder and say what you want changed
  ("put Tab on Raise and Q").
- **See it:** `./vortex draw` draws the picture above from the file as it is now.
- **Undo:** `git checkout keymap.kbd`, then `./vortex apply`.

When it's right, save it and bring the other Mac up to date:

    git commit -am "Tab on Raise and Q" && git push     # on this Mac
    ./vortex update                                     # on the other

GitHub redraws the picture after a push that changes the keymap, and commits it
(so `git pull --rebase` if a later push is refused).

### How to write a key

| To get | Write |
| --- | --- |
| a letter, number or symbol | `a` `1` `-` `=` `[` `]` `\` `;` `'` `,` `.` `/` `grv` (`` ` ``) |
| others | `ret` `esc` `tab` `spc` `bspc` `del` `left` `down` `up` `rght` `home` `end` `pgup` `pgdn` `f1` |
| with a modifier | `S-` Shift, `C-` Ctrl, `A-` Alt, `M-` Cmd: `S-1` is `!`, `M-S-3` is Cmd+Shift+3 |
| media | `prev` `pp` `next` `mute` `vold` `volu` |
| the key from the layer below | `_` |
| nothing | `XX` |
| something from `defalias` | `@name`: `@hd` is D, held for Cmd |

Everything else: [kanata's guide](https://github.com/jtroo/kanata/blob/v1.12.0/docs/config.adoc).

### Timing

In `keymap.kbd`, in milliseconds:

| If | Change |
| --- | --- |
| letters turn into shortcuts while typing | `require-prior-idle` up from 100 |
| shortcuts come out as letters | `require-prior-idle` down, or `280` (how long is a hold) down |
| Space makes capitals by accident | `200` in `sft` up |
| a quick Esc opens Lower, or Enter Raise | `tap-hold-press` to `tap-hold-release` in `low`, `rai` |

## The keys

| Hold | What's on it |
| --- | --- |
| (nothing) | QWERTY; home row held: Ctrl Alt Cmd Shift, Shift Cmd Alt Ctrl |
| **Lower**: just left of the spaces | left hand: lock, media, tabs, desktops, screenshots, Mission Control, app switcher (B, V); right hand: arrows on H J K L, symbols |
| **Raise**: just right of the spaces | numbers on the home row, their symbols above, brackets below; left space is Tab |

| Key | Tap | Hold |
| --- | --- | --- |
| just left of the spaces | Esc | Lower |
| left space; top right | Backspace; tap, then hold, to keep deleting | Cmd |
| right space | Space | Shift |
| just right of the spaces | Enter | Raise |
| top left | Esc | |
| Enter | Enter | Shift |
| right of `.` | `/` | |
| bottom row: second, right Alt, right Ctrl | mute, volume down, volume up | |
| bottom row: third | | Cmd |

Fn (bottom left), Fn1 and Pn work inside the keyboard. It has layers of its own: the
light under the left space should be red, and Fn and `,` brings red back.

## If it stops

    ./vortex status      # what is wrong
    ./vortex restart     # often enough, e.g. after the Mac has slept

To take it off: `./vortex uninstall`. The driver stays; to remove that too:

    bash '/Library/Application Support/org.pqrs/Karabiner-DriverKit-VirtualHIDDevice/scripts/uninstall/deactivate_driver.sh'
    sudo bash '/Library/Application Support/org.pqrs/Karabiner-DriverKit-VirtualHIDDevice/scripts/uninstall/remove_files.sh'
