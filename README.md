# EXON

A Linux terminal emulator with a live system interface, written in [Blood](https://github.com/anomalyco/blood).

EXON is **alpha**. Blood itself is pre-alpha and changes between versions, so the toolchain is pinned in
`workspace.blood`.

## Use

Install it as below, then open EXON from your apps. To have it open by itself:

```sh
exon autostart on      # opens at login, comes back after a crash; `off` undoes it
```

Your tabs, splits and folders come back too. Programs that were running don't, and neither does what they printed,
which is never written to disk. Closing the window closes EXON until you open it or log in again.

**Ctrl+Shift+P opens the command palette**, which finds everything else: type a few letters of an action, theme, panel
or keyword and press Enter. Themes, colors, scanlines, glow and text size show while you choose, and Esc goes back. Tab on an action gives
it another key.

| Keys | Action |
|---|---|
| Ctrl+Shift+P | Command palette |
| Ctrl+Shift+T | New tab |
| Ctrl+Shift+R / D | Split right / down |
| Alt+arrow | Go to the pane on that side |
| Ctrl+Shift+Z | Show only this pane, or all again |
| Ctrl+Shift+O | Pop this terminal out into its own window, or put it back |
| Ctrl+Shift+W | Close this pane |
| Ctrl+PageUp / PageDown | Switch tabs |
| Ctrl+Shift+B | Hide or show the side panels |
| Ctrl+Shift+C / V / F | Copy / paste / find |
| Ctrl+plus / minus / 0 | Bigger / smaller / normal text |
| Ctrl+Shift+Q | Close EXON |

Drag the gap between two panes to resize them. The small square on each side panel pops it out. GNOME draws no title
bar on these windows: move them with Super+drag.

## Servers

Save an SSH server once, then connect from the palette or with a click in the SERVERS panel:

```sh
exon server add web01 me@10.0.0.5:2222 --key ~/.ssh/work --about "Shop front end"
```

"Save a new server" in the palette does the same. The panel shows which servers answer: about once a minute, and only
while you can see it, EXON opens a connection to the SSH port and closes it. `--no-check` turns that off for a server.
Hosts in `~/.ssh/config` are listed too, but never checked or changed.

Connections are your system's own `ssh`, which asks for passwords and checks host keys itself; EXON stores neither. When
a connection drops, its pane stays and Enter connects again. After a restart, a server's tab waits for Enter.

## Settings

`exon settings` opens `~/.config/exon/settings.toml` in your editor; so does "Edit the settings file" in the palette. The
file explains each setting, and changes apply as soon as you save. The palette writes to the same file and keeps your
comments. A mistake shows in EXON's bottom bar, and everything else in the file still applies; `exon settings check` lists
all of them.

You can choose the theme, your own accent and background, scanlines and glow, text size, the startup animation, which panels sit on which
side, and every key.

## Keywords

A keyword is your own word for one or more commands. Make one while you work:

```sh
exon key add gear5 'ping -c 3 {host}' 'curl -sSI {host}'
gear5 example.com
```

`exon key` lists them, `exon key edit` opens the file, and `exon key starter` adds a ready-made set. `{host}` is a word
typed after the keyword, `{lines=50}` has a default, and `{message...}` takes the rest of the line. Values are passed to
the commands as arguments and are never run as code.

## Build

Needs Fedora or Ubuntu on x86-64, Blood 0.0.25, Clang 19 or newer, a Vulkan driver, `wgpu-native` v29 in `/usr/local`,
and the development packages for Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig.

```sh
tools/install.sh                               # builds, then installs into ~/.local; run again to update
blood check && blood lint && blood test        # after a change
tools/live/run.sh                              # drives the built program with real keys and clicks
```

## Layout

| Folder | Holds |
|---|---|
| `apps/cli` | `exon`, the command line that runs keywords |
| `apps/window` | `exon-window`, the terminal window |
| `pkg/layout` | how split panes share a tab |
| `pkg/commands` | every action, its key, and the palette's search |
| `pkg/settings` | the settings file |
| `pkg/servers` | saved servers and the `ssh` command for each |
| `pkg/reach` | whether a server answers |
| `pkg/keywords` | keyword rules and file format |
| `pkg/telemetry` | parsers for `/proc` |
| `pkg/theme` | palettes and contrast checks |
| `pkg/boot` | the startup animation |
| `packaging` | app entry, icon and login service |
| `tools` | the installer and the live tests |

Packages under `pkg/` never open a window or touch the system, so each is tested on its own. The exception is
`pkg/reach`, which uses the network. Code adapted from other
projects is listed in `THIRD-PARTY-NOTICES.md`.
