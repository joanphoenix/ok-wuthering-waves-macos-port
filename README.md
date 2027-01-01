# ok-wuthering-waves-macos-port

A macOS (Apple Silicon) port of [ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves), the image-recognition automation tool for *Wuthering Waves*, built on [ok-script](https://github.com/ok-oldking/ok-script). It runs against the native macOS game client.

| Version | |
| --- | --- |
| Upstream release | [v4.0.6](https://github.com/ok-oldking/ok-wuthering-waves/releases/tag/v4.0.6) |
| Vendored engine | **ok-script 3.0.39**, plus the macOS changes in [ok-script/MACOS_PATCHES.md](ok-script/MACOS_PATCHES.md) |
| Recorded in | [`.github/upstream.json`](.github/upstream.json), which the sync tooling keeps up to date |

> [!WARNING]
> As upstream says on the app's About page: this software is free and open source, meant for personal use only, and using it can get your game account banned. Use it only if you accept that risk. If anyone charged you for it, ask for a refund.

## Contents

- [What's different from upstream](#whats-different-from-upstream)
- [Features](#features)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [macOS permissions](#macos-permissions)
- [Launch modes](#launch-modes)
- [How it works on macOS](#how-it-works-on-macos)
- [Troubleshooting](#troubleshooting)
- [Updating](#updating)
- [How upstream syncing works](#how-upstream-syncing-works)
- [Development](#development)
- [License and credits](#license-and-credits)

## What's different from upstream

Upstream mainly targets Windows. This fork keeps upstream's tasks and game logic and adds a macOS layer:

- **Capture:** ScreenCaptureKit on macOS 14 and later, with CoreGraphics (Quartz) window capture as the fallback, instead of Windows Graphics Capture and BitBlt.
- **Input:** keyboard and mouse input sent as Quartz events, instead of Win32 messages.
- **Game discovery:** finds the native `Wuthering Waves.app` and its `Client-Mac-Shipping` process.
- **Echo detection:** uses ONNX Runtime (CoreML when available, otherwise CPU). Upstream's Windows setup uses OpenVINO.
- **Screen shapes:** besides 16:9, accepts 16:10 and other MacBook display ratios for most tasks.
- **Launcher:** `run_macos.sh` sets up a Python 3.12 virtual environment and installs [requirements-macos.txt](requirements-macos.txt). Upstream's `requirements.txt` is the Windows lock file and does not install on a Mac.
- **Single instance:** opening the tool a second time leaves the running copy alone. Upstream on Windows replaces it.
- **Not available on macOS:** the web interface (`--web`; upstream's `main_web*.py` files are left in place but unsupported here), and Windows-only features such as the child-session (Remote Desktop) mode, the Windows 11 cloud-game device, Task Scheduler scheduling, and the Auto HDR and GPU driver checks.

Since v4.0.5, upstream has an experimental Mac mode of its own ([docs/development/mac-foreground.md](docs/development/mac-foreground.md), in Chinese). It needs the Simplified Chinese client, the Asia server and a 1920 × 1080 full-screen main display, and covers only entering the game, reading daily status and a guarded Daily Task. This fork includes that code but doesn't use it: `main.py` always opens the fork's own app, so the `main.py enter`, `status`, `daily` and `mcp` commands in that guide don't apply here.

Every changed ok-script file is listed in [MACOS_PATCHES.md](ok-script/MACOS_PATCHES.md), and CI checks that the list is complete.

## Features

These are the tasks registered in [config.py](config.py):

- **Always-on helpers:** Auto Combat, auto pickup, dialogue skipping, auto login, fast travel, and a mouse-reset helper.
- **Daily activities and farming:** daily tasks, Echo farming, Nightmare Nests, Tacet Fields, Forgery Challenges, Simulation Challenges, and the weekly Garden.
- **Main story:** Auto Main Quest works through the tracked main quest. When it gets stuck, it notifies you, waits while you play, and then continues. On macOS it can't tell whether you are still pressing keys, so it may take control back sooner than on Windows.
- **Echo management:** merge, enhance, and change Echoes.
- **Multi-account:** multi-account configuration and daily tasks ([guide](docs/multi-account-config.md)).
- **Language limits:** Cultivation Resource Farm needs the Simplified Chinese game client and an exact 16:9 game window. So do the boss portrait picker, the named nest and Tacet Field pickers, and manual Standard Fusion. Change Echo appears only when the app language is Simplified Chinese, and Enhance Echo only when it is Simplified or Traditional Chinese.
- **Combat logic per character:** rotations for the resonators in [src/char](src/char).

A task being in the list does not mean every task and character rotation has been tested on every macOS version.

## Requirements

| What | Requirement |
| --- | --- |
| Mac | Apple Silicon, with a native `arm64` Python. Intel Macs and Python running under Rosetta are not supported. |
| macOS | macOS 14 or later gets ScreenCaptureKit capture; older versions fall back to Quartz capture. No oldest working version has been tested. |
| Python | **3.12.x**, installed before you run the launcher |
| Git | To clone and update the repository |
| Game | The native macOS *Wuthering Waves* client in `/Applications` or `~/Applications`, named `Wuthering Waves.app` or `WutheringWaves.app` |
| Game window | At least **1280 × 720**. 16:9 is the target ratio; on macOS, 16:10 and similar MacBook ratios are also accepted. The tool can resize the window to 1280 × 720, 1600 × 900, 1920 × 1080, or 2560 × 1440. |
| Permissions | Screen Recording and Accessibility, and possibly Automation (see [macOS permissions](#macos-permissions)) |
| Network | To clone the repository and download packages on first launch or after dependency changes |

## Quick start

### 1. Install Git and Python 3.12

<<<<<<< ours
With [Homebrew](https://docs.brew.sh/Installation):
=======
Apple 芯片的 Mac 有实验性支持，仅限国际服客户端。发布页的“Mac（Apple 芯片，实验性）”一节会列出该版本的 DMG，没有这一节的版本不含 Mac 安装包。要求和用法见 [Mac 说明](https://github.com/ok-oldking/ok-wuthering-waves/blob/master/docs/development/mac-foreground.md)。

如果 GitHub 下载较慢，可以从 [百度网盘](https://pan.baidu.com/s/1-Hi0nBcLW9dZvg3zSpENng?pwd=vjg2)（提取码 `vjg2`）或 [夸克网盘](https://pan.quark.cn/s/1315d900b582) 免费下载 ok-ww。
>>>>>>> theirs

```bash
brew install git python@3.12
```

Any other Python 3.12 works too, as long as `python3.12` is on your PATH. Another Python version won't pass the launcher's check.

Check both tools:

```bash
git --version
python3.12 -c 'import platform, sys; print(sys.version, platform.machine()); assert sys.version_info[:2] == (3, 12); assert platform.machine() == "arm64"'
```

It should print Python 3.12 and `arm64`. If it prints `x86_64`, your terminal or Python is running under Rosetta; open a native terminal and use an Apple Silicon Python.

### 2. Clone the repository

```bash
git clone https://github.com/joanphoenix/ok-wuthering-waves-macos-port.git
cd ok-wuthering-waves-macos-port
```

The HTTPS URL works without GitHub SSH keys.

### 3. Grant permissions

Give your terminal (or whichever app you launch from) **Screen Recording** and **Accessibility**, as described in [macOS permissions](#macos-permissions). Quit and reopen that app after changing them.

### 4. Launch

```bash
./run_macos.sh
```

The first launch creates a `.venv` folder, installs the packages, and opens the app, so it takes a while. **The launcher does not install Python.** If a package install is interrupted, the next launch retries it. When `run_macos.sh`, `requirements-macos.txt`, or the project's or ok-script's package metadata changes, the next launch reinstalls.

If you get `permission denied`, run `chmod +x run_macos.sh` once.

### 5. Set up the game and start a task

1. Open the game and log in.
2. Use a window or resolution of at least 1280 × 720 (see [Requirements](#requirements)).
3. In the tool's **Game Hotkey** settings, match your in-game key bindings. The defaults are `Q` for Echo, `E` for Resonance Skill, and `R` for Liberation.
4. Before using Auto Combat, give every team member a main Echo and turn off Auto Sprint in the game.
5. Check the task's settings, start it, and click back into the game.

Keep the game visible and in front while a task runs. If you switch to another app, input stops, held keys and buttons are released, and the task stops. Click back into the game and start the task again.

## macOS permissions

Open **System Settings → Privacy & Security** and turn these on for the app you launch from (Terminal, iTerm, your editor, and so on):

| Permission | Why the tool needs it |
| --- | --- |
| **Screen Recording** (or Screen & System Audio Recording) | To see the game window |
| **Accessibility** | To send keyboard and mouse input. Screen Recording alone does not allow input, and the tool shows an error when this one is missing. |
| **Automation → System Events** | macOS asks the first time the tool needs it. It is used to bring the game to the front when the normal way doesn't work (macOS 14 and later), and to resize the game window. Allow it when asked. |

macOS ties permissions to the app that started the tool. If you switch from Terminal to iTerm or an editor, grant them again for the new app. If macOS lists the Python process separately, turn it on there too. Quit and reopen the launching app after any change.

## Launch modes

Run these from the repository folder:

| Mode | Command | What it does |
| --- | --- | --- |
| App | `./run_macos.sh` | Opens the desktop app |
| Debug | `./run_macos.sh --debug` | Opens the app in debug mode |
| Update manager | `./run_macos.sh --updater` | Opens the PyAppify update manager for this checkout |

Every mode checks the Python environment and installs missing packages first.

If the tool is already open, a second launch waits about 5 seconds, then gives up and leaves the running copy alone. Close the first one before starting another.

## How it works on macOS

- **Capture:** on macOS 14 and later the game window is streamed with ScreenCaptureKit. On older macOS, or if the stream stops delivering frames, the tool switches to CoreGraphics (Quartz) window capture, which Apple has deprecated. To always use Quartz, launch with `OK_MAC_CAPTURE=quartz ./run_macos.sh`.
- **Input:** the default `PostMessage` setting sends Quartz events on macOS, and only while the game has focus. The `Pynput` setting uses native macOS key codes for the keyboard and Pynput for the mouse.
- **Echo detection:** the YOLOv8 Echo model runs on ONNX Runtime, with the CoreML provider when it is available and the CPU otherwise.
- **Text recognition:** PP-OCRv6 runs on the CPU.
- **Notifications:** task notifications appear as macOS notifications.
- **Look and feel:** the macOS system font, Menlo for monospaced text, the native window frame, and light, dark, or follow-system themes.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `git` or `python3.12` not found | Install them (step 1), open a new terminal window, and run the checks again. |
| `Python 3.12 is required` | Make sure `python3.12` is on your PATH. The launcher only falls back to `python3` when `python3.12` is missing, and that still has to be 3.12. |
| `Recreate .venv with Python 3.12` | Close the tool, rename `.venv` to something like `.venv-old`, and launch again with Python 3.12 available. Leave `configs/` alone, since it holds your settings. |
| Package download or install fails | Read the first error in the terminal, check your connection and that Python is `arm64`, then run the same command again. A failed install is retried on the next launch. |
| Game not detected | Start the game first. Check that it is in `/Applications` or `~/Applications` with one of the names under [Requirements](#requirements). |
| Black or missing capture | Check Screen Recording for the app you launched from, quit and reopen it, and keep the game visible. You can also try `OK_MAC_CAPTURE=quartz ./run_macos.sh`. |
| Game is found but doesn't react to input | Check Accessibility, click into the game, and check the Game Hotkey settings. |
| The game isn't brought to the front, or its window isn't resized | Check **Privacy & Security → Automation** and allow your launching app to control System Events. |
| Resolution or aspect-ratio error | Use a window of at least 1280 × 720 in 16:9 or a MacBook ratio. Cultivation Resource Farm needs exact 16:9. |
| A task stopped after you moved or minimized the game | Bring the game back on screen and in front, then start the task again. |
| A second launch seems to do nothing | Another copy is running. Close it, then launch again. |
| No notifications | Check **System Settings → Notifications** and your Focus settings. |
| Combat keeps targeting enemies without attacking | Make sure every character has a main Echo, check your key bindings, and keep the game in front. |

### Logs and bug reports

Logs are in the `logs/` folder of the repository:

- `logs/ok-ww.log`: the app log.
- `logs/ok-ww_error.log`: app errors.
- `logs/launcher.log` and `logs/launcher_error.log`: launcher logs, when that launcher path is used.

Errors that happen before the app starts, such as package install problems, may only show in the terminal. Copy that output into your report.

[Open an issue in this fork](https://github.com/joanphoenix/ok-wuthering-waves-macos-port/issues) with your macOS version, Mac chip, Python version and architecture, the repository commit (`git rev-parse --short HEAD`), the launch mode, the game resolution, steps to reproduce, and the relevant logs. Remove personal information from logs and screenshots first. Please report macOS problems here rather than upstream.

## Updating

**From the app:** open **About**, click **Check for updates**, pick `main`, and click **Update**. The app closes, updates the checkout, checks the packages, and starts again. This needs a checkout with no changes to tracked files.

**By hand:** stop any task and close the tool, then in the repository folder:

```bash
git status            # should show no changes to tracked files
git pull --ff-only
./run_macos.sh
```

If Git reports local changes or diverged history, sort those out first. Keep `configs/` when rebuilding the Python environment.

## How upstream syncing works

The upstream release and ok-script version this fork is on are recorded in [`.github/upstream.json`](.github/upstream.json).

- **Daily check:** the [Upstream sync workflow](.github/workflows/upstream_sync.yml) runs every day at 09:17 UTC. When upstream has a newer release, it opens a pull request named `Sync with upstream vX.Y.Z`. The PR is a draft when any file needs a manual merge. If GitHub Actions isn't allowed to open pull requests, it opens an issue instead.
- **Run it now:** start the workflow from the **Actions** tab, optionally with a specific upstream tag.
- **CI on sync PRs:** pull requests opened with the default `GITHUB_TOKEN` don't start other workflows. To have CI run on them automatically, add a fine-grained token with Contents and Pull requests write access as the `UPSTREAM_SYNC_TOKEN` repository secret.

To sync by hand from a clean checkout:

```bash
python3 .github/scripts/sync_upstream.py --check        # list the upstream releases this fork is missing
python3 .github/scripts/sync_upstream.py                # apply them and write upstream-sync-report.md
python3 .github/scripts/sync_upstream.py --to vX.Y.Z    # sync to a specific upstream tag
```

The fork shares no git history with upstream, so the script applies the diff between two upstream release tags with a 3-way merge. When the release moves the ok-script version, it also applies the diff between the two ok-script releases on PyPI to `ok-script/`. Files that need attention are listed in the report.

When resolving conflicts:

- Keep the macOS code paths.
- If you change a file under `ok-script/`, list it in [MACOS_PATCHES.md](ok-script/MACOS_PATCHES.md). `sync_upstream.py --patches` and macOS CI check that the list is complete.
- Add new macOS runtime packages to `requirements-macos.txt` or the vendored package metadata, and guard new Windows-only imports.

## Development

The [macOS CI workflow](.github/workflows/macos.yml) runs on every pull request and every push to `main`, on `macos-latest` with Python 3.12. It runs the app's tests, the vendored ok-script tests, a check that ScreenCaptureKit capture is available, and the `MACOS_PATCHES.md` completeness check. It does not test live gameplay, and it doesn't establish a minimum macOS version.

To run the tests locally after one launch has created `.venv`:

```bash
./.venv/bin/python -m pip install -e './ok-script[dev]'
QT_QPA_PLATFORM=offscreen PYTHONPATH=ok-script:. ./.venv/bin/python -m pytest -q tests
QT_QPA_PLATFORM=offscreen PYTHONPATH=ok-script:. ./.venv/bin/python -m pytest -q ok-script/tests
```

Windows-only upstream tests are skipped on macOS (see `ok-script/tests/conftest.py`).

More reading:

- [Upstream changelog](CHANGELOG.md)
- [Contributor guide](docs/development/contributing.md)
- [Multi-account configuration](docs/multi-account-config.md)
- [Vendored ok-script](ok-script)

Some documentation inherited from upstream describes Windows behavior, Windows packages, and background automation. For macOS setup and the foreground-input requirement, go by this README and `run_macos.sh`.

## License and credits

This repository is licensed under the **GNU Affero General Public License, version 3**; see [LICENSE.txt](LICENSE.txt). Vendored components keep their own license notices.

Thanks to [ok-oldking/ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves) and [ok-script](https://github.com/ok-oldking/ok-script) for the upstream projects. Game assets, names, and trademarks belong to Kuro Games.
