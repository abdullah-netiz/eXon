# EXON

**A cyberpunk terminal for Linux.** Real tabs, split panes and a live view of your machine around them, plus workspaces for
your projects, a history you can search, an assistant that explains errors, your own command words, saved SSH servers, and
research tools that stick to what you're allowed to test.

![EXON with three terminals in the middle and live panels on both sides](docs/images/main.png)

> EXON is **alpha**: it works and is tested, but it is young. It is written in [Blood](https://github.com/anomalyco/blood),
> a new language that still changes.

## Set it up

You need **Ubuntu 24.04**, **Fedora 40**, **Debian 13** or newer, on an Intel or AMD computer from about 2015 or later.

```sh
curl -fLO https://github.com/abdullah-netiz/eXon/releases/latest/download/exon-linux-x86_64.tar.gz
tar -xzf exon-linux-x86_64.tar.gz
exon-linux-x86_64/install.sh
```

That puts EXON into your home folder, without `sudo`. If your system lacks something EXON uses, it tells you the command that
installs it. Then open **EXON** from your apps.

To have it open by itself whenever you log in, type this in EXON:

```sh
exon autostart on
```

## How it looks

| | |
|---|---|
| ![An error on the left, and the assistant explaining it on the right](docs/images/assistant.png) **An assistant that asks first.** Ctrl+Shift+E explains the last command. Pick a suggestion and it waits at your prompt. | ![The command palette with research commands](docs/images/palette.png) **One palette for everything.** Press Ctrl+Shift+P, type a few letters, press Enter. |
| ![The EXON logo appearing out of broken characters](docs/images/startup.png) **It starts with a glitch** you can see and hear. Any key skips it, and the palette sets its volume. | ![A research case with its runs and a finding, in cyan](docs/images/cyan.png) **Your colors.** Six themes, your own accent, and sliders for scanlines and glow. |

The pictures show EXON at work on a small made-up network. Every number on the panels is a real reading, never decoration.

## First five minutes

Press **Ctrl+Shift+P**. That palette finds everything, so it's the only key you have to remember. Then try these:

**Make your own command.** One word can run several commands:

```sh
exon key add gear5 'ping -c 3 {host}' 'curl -sSI {host}'
gear5 example.com
```

`exon key starter` adds a ready-made set with names from anime. `scouter` reads your machine's power level.

**Find a command again.** Press **Ctrl+Shift+H** and type any word you remember, or the project it was for. Enter puts it at
your prompt.

![Searching the command history for npm, in the workspace shop](docs/images/history.png)

**Give each project its own tabs.** Search "new workspace" in the palette. Switch with **Ctrl+Shift+S** or a click on a name at
the top; programs in the others go on, and everything is back after a restart.

**Look away while it works.** When a long command ends or a program calls for you in a terminal you aren't looking at, a notice
glitches in at the top right. Click it to go there. While you're in another program, your desktop tells you.

![Two notices, one of them still breaking out of the noise](docs/images/notices.png)

**Open what you see.** Hold **Ctrl** and click a web address or the name of a file. Files open in your editor, at the right line.

**Ask when something goes wrong.** Press **Ctrl+Shift+E** and the assistant explains the last command. It uses the
[Claude Code](https://claude.com/claude-code) that is on your computer, or another program that you choose.

**Save a server,** then connect to it from the palette or with a click:

```sh
exon server add web01 me@10.0.0.5
```

**Change the look.** In the palette, type `theme`, `glow` or `scanlines`. You see the change before you keep it.

## Keys

| Keys | What they do |
|---|---|
| **Ctrl+Shift+P** | Command palette |
| **Ctrl+Shift+H** | Search your command history |
| **Ctrl+Shift+S** | Switch workspace |
| **Ctrl+Shift+E** | Explain the last command |
| **Ctrl+click** | Open a link or a file |
| Ctrl+Shift+N | Go to where the last notice came from |
| Ctrl+Shift+A | Ask the assistant anything |
| Ctrl+Shift+T / W | New tab / close this pane |
| Ctrl+Shift+R / D | Split right / down |
| Alt+arrow | Go to the pane on that side |
| Ctrl+Shift+Z | Show only this pane, or all again |
| Ctrl+Shift+O | Pop this terminal out, or put it back |
| Ctrl+Shift+B | Hide or show the side panels |
| Ctrl+Shift+C / V / F | Copy / paste / find |
| Ctrl+plus / minus | Bigger / smaller text |

To change one, select the action in the palette and press Tab.

## Research

**Only test what you own or have written permission to test.** EXON helps you stay inside that line. You start by saying
what you may test and until when:

```sh
exon case new shop --allow '*.shop.example' --allow 10.0.0.0/24 --exclude 10.0.0.1 --until 30d
```

![A website's headers with remarks about what is worth a look](docs/images/magenta.png)

| Command | What it tells you |
|---|---|
| `exon dns shop.example` | DNS records, and missing protection against forged mail |
| `exon http www.shop.example` | headers, cookies, certificate, redirects |
| `exon ports 10.0.0.5` | open ports, the programs behind them, and what changed since last time |
| `exon discover 10.0.0.0/24` | the devices in a network |
| `exon packets 10.0.0.5` | who talks to whom |
| `exon hash setup.iso --is HASH` | whether a file is the one it should be |
| `exon logs` | logins, password guessing and attacks in a log |

Modules that reach a target refuse everything the case doesn't allow, and everything after its last day. Each run is
written down. `exon finding add --from 12.1` keeps a remark, and `exon report` turns it all into a document.

The limits apply to EXON's modules and to keywords you mark with `--scan`. Commands you type yourself are yours.

## Good to know

- **It stays out of the way.** With the window in view EXON uses about 1% of one processor core, and about 0.2% when covered
  (measured on a 2018 laptop chip, a Ryzen 3 2200U). Memory is about 55 MB.
- **It keeps your place.** After a restart your workspaces, tabs, splits and folders are back. What programs printed is never saved.
- **Your history is yours.** Commands are noted in a file that only you can read. One typed after a space is not noted, and those
  with a password in them are dropped at the next start.
- **Your secrets stay yours.** Connections are your system's own `ssh`. EXON never stores a password.
- **The assistant only talks.** It can't read your files or run anything. You see what is sent before it goes, with passwords
  and keys masked, and a command it suggests runs only when you say so.
- **Mistakes don't lock you out.** If a settings file has an error, EXON names it in the bottom bar and uses the rest.

The **[guide](docs/guide.md)** covers settings, servers, keywords and research in full, and `exon help` is always there.

## Update, or remove

To update, run the same three lines as in [Set it up](#set-it-up), then close EXON and open it again. What is new is in the
[changelog](CHANGELOG.md).

```sh
exon-linux-x86_64/install.sh --remove         # remove EXON and keep your own files
```

## If something goes wrong

| | |
|---|---|
| **"could not open a window"** | EXON needs a graphics driver with Vulkan. On Fedora: `sudo dnf install mesa-vulkan-drivers`. On Ubuntu: `sudo apt install mesa-vulkan-drivers`. |
| **It is slow in a virtual machine** | Without a graphics card, the processor draws everything. EXON then leaves out the scanlines and the blinking cursor by itself. Hiding the side panels (Ctrl+Shift+B) saves the most after that. |
| **`exon: command not found`** in another terminal | Log out and in once, so that `~/.local/bin` is on your `PATH`. |
| **A popped-out window won't move** | GNOME draws no title bar on it. Hold the Super key and drag. |
| **A key does nothing** | Your desktop may use it already. Give the action another key in the palette, with Tab. |

Anything else: [open an issue](https://github.com/abdullah-netiz/eXon/issues) and add the output of `exon --version`.

## Help build it

This builds EXON from its source on Fedora or Ubuntu. It asks before it uses `sudo`, and takes a few minutes:

```sh
git clone https://github.com/abdullah-netiz/eXon.git
cd eXon
./setup.sh
```

```sh
blood check && blood lint && blood test        # after a change
tools/live/run.sh                              # drives the built program with real keys and clicks
```

How the code is laid out is in the [guide](docs/guide.md#the-code). GitHub runs all of this on every push, and tries the
download in clean systems. Known gaps: input methods (for example for Chinese or Japanese) and screen readers don't work yet.

## License

[MIT](LICENSE). Code taken from other projects is listed in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
