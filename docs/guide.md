# The EXON guide

The [README](../README.md) gets you started. This is the rest.

- [Windows and panes](#windows-and-panes)
- [Links](#links)
- [Notices](#notices)
- [Workspaces](#workspaces)
- [Command history](#command-history)
- [Settings](#settings)
- [Keywords](#keywords)
- [The assistant](#the-assistant)
- [Servers](#servers)
- [Research](#research)
- [Where things are kept](#where-things-are-kept)
- [Building by hand](#building-by-hand)
- [Releases](#releases)
- [The code](#the-code)

## Windows and panes

Drag the gap between two panes to resize them. The small square on each side panel pops it out into a window of its own, and
closing that window puts it back. GNOME draws no title bar on these windows: move them with Super+drag.

With `exon autostart on`, EXON opens at login and comes back after a crash. Closing the window closes EXON until you open it
or log in again. Programs that were running don't come back, and neither does what they printed.

More keys than the README lists: Ctrl+PageUp and Ctrl+PageDown switch tabs, Ctrl+Shift+Up and Ctrl+Shift+Down jump between
commands, Ctrl+0 brings the normal text size back, and Ctrl+Shift+Q closes EXON.

## Links

Point at a web address, a mail address or a place in a file, such as `src/main.c:12:3`, and it lights up. The bottom bar says
where it leads, which can differ from its words. **Ctrl+click** opens it. In a program that uses the mouse itself, it is
Ctrl+Shift+click. While you hold Ctrl, the names of files and folders light up too, for example those that `ls` prints.

| | |
|---|---|
| Web and mail addresses | open in your usual program for them |
| Text files, scripts too | open in your editor (`$VISUAL` or `$EDITOR`), at the line if there is one |
| Folders | open in a new tab |
| Pictures, videos, sound, PDFs | open in your usual program for them |
| Anything else | stays closed, because it could be a program |

Any program can print a link, so a click never runs anything. Files on a server you are connected to can't be opened from here.
If your browser is open already, GNOME may only say that it is ready instead of bringing it to the front.

## Notices

A notice glitches in at the top right of EXON when, in a terminal you aren't looking at,

- a command ends that took 10 seconds or more, with its result and how long it took,
- a program rings the bell,
- a program sends a notification (`OSC 9`, `OSC 777` or kitty's `OSC 99`); these also show for the terminal in front of you,
- a server's connection or another program ends in trouble.

Click it, or press **Ctrl+Shift+N**, to go there. A small red mark on the tab or the workspace stays until you have looked. A bell
in the terminal you look at only shakes its border.

While another program has the keyboard, your desktop shows the notice too, in its own style: GNOME doesn't let programs draw
theirs. A click there brings EXON forward, where the notice glitches in again.

**Claude Code** can tell you when it needs you. Type `/config` in it, and set "Local notifications" to Ghostty, whose way EXON
understands. Then the notice says what it wants, such as "Claude needs your permission: Bash".

**From a script:** `make; exon notify "make is done"`. It works over SSH as well, where the same is
`printf '\e]777;notify;Title;Text\a'`.

`exon settings` turns each kind on or off:

```toml
[notices]
style = "glitch"            # or "still", without movement, or "off"
bell = true
commands = 10               # seconds; 0 is never
desktop = true

[effects]
notice_sound = 0.3          # 0 is silent
```

## Workspaces

A workspace is a project with its own tabs. "New workspace for this folder" in the palette makes one for the Git project you are
in, or for the folder if it isn't one. **Ctrl+Shift+S** switches, and so does a click on a name in the top bar. `main` holds the
tabs that belong to no project.

- Programs in a workspace that isn't on screen go on.
- After a restart the one you were in comes back at once, and each of the others when you open it, with its tabs, splits and
  folders. Programs are not started again by themselves.
- "Close it and end its tabs" in the palette ends what runs in it. It stays in the list.

`exon workspace edit` opens `~/.config/exon/workspaces.toml`, where a workspace can also say what to start:

```toml
[shop]
folder = "~/work/shop"
about = "Web shop"
tabs = [["npm run dev", "git status"], ["exon server connect web01"]]
```

That is a list for each tab, with a command for each of its panes; `""` is a plain shell. These run when you open a workspace that
isn't running yet, but never by themselves when EXON starts.

## Command history

**Ctrl+Shift+H** searches the commands you ran. It starts from what you have typed at the prompt.

- Every word counts, in any order, and can stand in the command or in the name of its folder: `npm shop` finds the npm commands
  you ran in the shop. If nothing matches, small typos are forgiven.
- What you used in this folder, lately and often comes first. Failed commands are marked and come later.
- **Tab** narrows it to this folder, this project, or what failed.
- **Enter** puts the command at your prompt, and you press Enter again to run it. The last line hands your words to the
  assistant, which looks through the commands for the one you describe. As always, you see what is sent first.

`exon history npm shop` does the same in any terminal, and `exon history forget WORDS` takes commands out again.

EXON notes each command with its folder, time, duration and result in `~/.local/state/exon/history`, which only you can read. This
works for Bash. Your `~/.bash_history` is searched too, but never changed. A command typed after a space is not noted. Commands
with a password that EXON recognizes are dropped when it starts next. `record = false` under `[history]` in the settings turns
noting off.

## Settings

`exon settings` opens `~/.config/exon/settings.toml` in your editor, and so does "Edit the settings file" in the palette. The
file explains each setting. Changes apply as soon as you save. The palette writes to the same file and keeps your comments.

You can choose the theme, your own accent and background, scanlines and glow, the text size, the startup animation and its sound, notices,
which panels sit on which side, and every key. A mistake shows in EXON's bottom bar while the rest of the file still applies;
`exon settings check` lists all of them.

Without a graphics card, as in many virtual machines, the processor has to draw EXON. Two settings start as `auto` for that
reason: there are then no scanlines and the cursor doesn't blink, because those two would cost it five to six times as much.
To have them anyway, give `scanlines` a number or set `cursor_blink` to `true`.

## Keywords

A keyword is your own word for one or more commands. Make one while you work, and it exists at once in every open pane:

```sh
exon key add gear5 'ping -c 3 {host}' 'curl -sSI {host}'
```

| In a command | Means |
|---|---|
| `{host}` | a word you type after the keyword |
| `{lines=50}` | the same, with a default |
| `{message...}` | the rest of the line |

`--confirm` asks before running, `--keep-going` carries on after a step fails, and `--scan host` says that `{host}` is a target:
the keyword then only runs on what your open case allows, and each run is written down there.

What you type after a keyword is passed on as a plain value and never run as code. A keyword can't take the place of an
installed program. `exon key` lists yours, and `exon key edit` opens the file.

## The assistant

| | |
|---|---|
| Ctrl+Shift+E | explain the last command: what it printed and how it ended |
| Ctrl+Shift+A | ask anything; nothing from your terminal is sent along |
| `exon ask how do I find big files` | the same, in any terminal |
| `make 2>&1 \| exon ask why` | ask about what a program prints |

It opens beside your terminal. Type a number to put that command at your prompt, where you can change it and press Enter
yourself. Type anything else to ask more, or press Enter to leave.

**What is sent.** Your question, the name of your system and shell, and with Ctrl+Shift+E or a pipe also the command, its folder
and its output, shortened to the first 20 and last 140 lines. EXON says so before it sends anything of that, and `v` shows every
word. Passwords, keys and tokens that it recognizes are replaced by `[hidden]`; it can't recognize all of them, so have a look.
When a research case is open, it reminds you that results may be confidential.

**What it can do.** Talk. It is started without any tools, in an empty folder, so it can't read your files, change them or run
anything, and it keeps no record of the conversation. What a program printed is marked as something to explain and not to obey,
and commands that delete or overwrite are pointed out in red. It can still be wrong: read a command before you run it.

**Who answers.** Claude Code, as you are signed in there, so questions count towards your plan. `exon settings` can change that:

```toml
[assistant]
provider = "claude-code"                   # or "command", or "off"
model = "sonnet"                           # leave it out for Claude Code's own choice

# Any program that reads a question from its input and prints an answer, for example one that runs here:
provider = "command"
command = ["ollama", "run", "llama3.2"]
```

## Servers

```sh
exon server add web01 me@10.0.0.5:2222 --key ~/.ssh/work --about "Shop front end"
```

"Save a new server" in the palette does the same. `--through NAME` goes by way of another server.

The panel shows which servers answer. About once a minute, and only while you can see the panel, EXON opens a connection to
the SSH port and closes it; the server's log may show that. `--no-check` turns it off for a server. Hosts in `~/.ssh/config` are
listed too, but never checked or changed.

Your system's own `ssh` asks for passwords and checks host keys. When a connection drops, its pane stays and Enter connects
again. After a restart, a server's tab waits for Enter.

## Research

### Cases

A case is one piece of work that somebody allowed. `exon case new` asks for what it needs, or takes it all at once:

```sh
exon case new shop --allow '*.shop.example' --exclude pay.shop.example --until 2027-02-15 \
    --permission "Statement of work, signed by J. Doe on 12 January"
```

| You write | It covers |
|---|---|
| `shop.example` | that name only |
| `*.shop.example` | every name below it, but not `shop.example` itself |
| `10.0.0.5`, `10.0.0.0/24` | an address or a range, at most a /16 at a time |

- **Excluded always wins.** A name is also refused when it leads to an excluded address, and an address when an excluded name lives there.
- **A name that isn't listed** is allowed only if all its addresses are.
- **An excluded `*.name`** covers names only. EXON can't list every name below a domain, so exclude their addresses too if you plan to scan ranges.
- **Redirects** are followed only while they stay inside the case, and never from a website to this computer.
- **This computer** itself is always allowed.
- **A case that is over,** or whose file has a mistake, allows nothing.

`exon case check NAME` says whether something is allowed, without touching it.

### Modules

Each module runs a well-known tool (`dig`, `curl`, `nmap`, `tcpdump`, `sha256sum`, `journalctl`) and explains its answer. `exon help dns`
lists their options. `exon dns` asks your own DNS server and not the target, so it works without a case, and so do `hash` and `logs`.

**Packets.** `exon packets` captures only packets to and from the target, for 30 seconds unless you say otherwise. It asks for
your password every time, because only that one capture runs with more rights. EXON itself never does. To capture without a
password, or without `sudo` at all, install Wireshark's command line tools and join its group, then log out and in once:

```sh
sudo dnf install wireshark-cli          # Ubuntu: sudo apt install wireshark-common
sudo usermod -aG wireshark $USER
```

From then on, any program you run may capture packets too. `exon packets --read FILE` explains a capture you already have.

**Files.** Remember a folder now, and see later what changed:

```sh
exon hash /etc --save before.txt
exon hash /etc --known before.txt
```

**Limits to know about.** Remarks are hints and not proof: "no SPF record" is a fact, but "Redis is within reach" only says that a port
is open. `exon ports` looks at the 1000 most common TCP ports unless you name others. A program that EXON doesn't start itself,
such as an `nmap` you type, is never checked.

### Results, findings and the report

```sh
exon case runs                   # everything that was run or refused
exon case search nginx           # find text in all results
exon finding add --from 12.1     # keep remark 1 of run 12
exon finding                     # list them, the worst first
exon report                      # write report.md
```

Cookie values are hidden on screen and never saved. Text from servers and logs is cleaned before it is shown, so it can't
change your terminal, and quoted in the report so that it can't become a link or a picture there.

## Where things are kept

| | |
|---|---|
| `~/.config/exon/` | `settings.toml`, `keywords.toml`, `servers.toml`, `workspaces.toml` |
| `~/.local/share/exon/cases/` | one folder for each case; only you can open it |
| `~/.local/state/exon/` | your workspaces with their tabs and folders, your command history, and which case is open |

A case folder is complete in itself: copy it, encrypt it or delete it as a whole. EXON does not encrypt it.

## Building by hand

`./setup.sh` does all of this. On another system you need Blood 0.0.25, Clang 19 or newer, a Vulkan driver, `wgpu-native` v29 in
`/usr/local`, and the development packages for Wayland, XCB with RandR, xkbcommon, FreeType, HarfBuzz and Fontconfig. Then:

```sh
tools/install.sh                 # builds, then installs into ~/.local
```

## Releases

GitHub builds and tests every push to `dev` and `main` with `.github/workflows/build.yml`. The download is under "Artifacts" on
the page of each run. To release a version:

1. On `dev`, raise the version in `apps/cli/main.blood`, `apps/cli/package.blood` and `apps/window/package.blood`, and write what
   is new in `CHANGELOG.md`.
2. Merge `dev` into `main`.

When every test has passed, the new version is on the [releases page](https://github.com/abdullah-netiz/eXon/releases). A merge
without a new version number releases nothing.

The download holds `wgpu-native` and parts of Blood, so their licences go along. When `setup.sh` names a newer `wgpu-native`, run
`tools/library-licenses.py` again. To try a download in clean systems yourself, with podman or docker:

```sh
tools/package.sh                             # only works with programs built on Ubuntu 24.04
tools/try-download.sh fedora:44 ubuntu:24.04
```

## The code

| Folder | Holds |
|---|---|
| `apps/cli` | `exon`, the command line: the assistant, keywords, servers, cases and the research modules |
| `apps/window` | `exon-window`, the terminal window |
| `pkg/assistant` | what is asked, what is masked, and how an answer is read |
| `pkg/page` | text and tables for the terminal |
| `pkg/research` | what a case allows, and how each tool's answer is read |
| `pkg/notices` | what a notice says, when it leaves, and how it glitches |
| `pkg/links` | what a click on a link may open |
| `pkg/history` | the commands that were run, and how one is found again |
| `pkg/workspaces` | the file of workspaces |
| `pkg/layout` | how split panes share a tab |
| `pkg/commands` | every action, its key, and the palette's search |
| `pkg/settings` | the settings file |
| `pkg/servers` | saved servers and the `ssh` command for each |
| `pkg/reach` | name lookup, and whether a server answers |
| `pkg/keywords` | keyword rules and file format |
| `pkg/telemetry` | parsers for `/proc` |
| `pkg/theme` | palettes and contrast checks |
| `pkg/boot` | the startup animation |
| `packaging` | app entry, icon, login service, and the licences of what the download holds |
| `tools` | the installer, the download and the live tests |

Packages under `pkg/` never open a window or touch the system, so each is tested on its own. The exception is `pkg/reach`, which
uses the network. A new research module is a function that turns a tool's output into an `Outcome` in `pkg/research`, and a few
lines in `apps/cli/research.blood` that run the tool; asking the case, writing the run down, saving and showing come with it.

The live tests run on a private desktop and in a private network, so nothing appears on your screen or leaves your computer.
They need mutter, Xwayland, ImageMagick, OpenSSH's server, Python with PyGObject and, for the scans, nmap.
