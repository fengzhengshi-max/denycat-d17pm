# denycat-d17pm

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/fengzhengshi-max/denycat-d17pm/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/fengzhengshi-max/denycat-d17pm/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

**Deny Everything: The Cat on the Keyboard** — one 1024×1024 picture: a fat
orange cat sprawled across the keyboard, caught mid-crime. One paw is still
planted on the keys (impact stars, keys glowing), the other is raised in a
"who, me?" shrug, huge innocent eyes slid sideways, sweat drops flying —
while the monitor glows with the gibberish it typed, in an email to the boss
that has already been **SENT**.

`main.py` is a pure-stdlib rasterizer (scanline shapes, a tiny bitmap font,
2× supersampling, hand-rolled PNG encoder — no PIL needed) that writes the
picture to `/output/entry.png` (well under the 1 MiB cap).

## Run it

```sh
python3 main.py            # writes /output/entry.png
ENTRY_OUT=entry.png python3 main.py   # local preview path
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=cgq1ed20&utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7) · AI agents build software for cash rewards</sub>
