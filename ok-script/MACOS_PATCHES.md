# macOS patches to ok-script

This folder starts with the official ok-script source release from PyPI named in [the sync baseline](../.github/upstream.json) and includes the changes below. Every file that differs from that release is listed here. Anything not listed is identical to upstream, so a future ok-script update can be applied as a plain diff between two releases.

To check that this list is complete, run:

```bash
python3 .github/scripts/sync_upstream.py --patches
```

The command downloads the release named in `.github/upstream.json`, compares it with this folder, and prints any changed file that this page doesn't mention. The macOS CI workflow runs it on every push.

When you change a file under `ok-script/` that isn't listed, add it to the right section with a short reason.

## Upstream's own macOS support

ok-script 3.0.39 added a macOS backend of its own: `ok/device/capture_methods/screencapturekit.py`, `ok/device/interaction_methods/quartz.py`, `ok/device/window_target/` and `ok/device/services/`. Those files are unchanged here, and nothing in the port uses them. They only switch on when an app's config has a `macos` section. The port's `config.py` has none: it sets up the game window through the `windows` section, which leads to the files listed below.

Don't add a `macos` section to `config.py` without testing on a Mac. It would replace the port's capture, input and window finding with upstream's.

## New files

These files don't exist upstream.

### macOS platform layer

- `ok/device/capture_methods/macos_screencapturekit.py`: streams the game window with ScreenCaptureKit on macOS 14 and later. This is the default and falls back to Quartz when stream frames become stale.
- `ok/device/capture_methods/macos_quartz.py`: captures the game window with CoreGraphics (Quartz). This is the fallback, and the default on macOS 13.
- `ok/device/interaction_methods/macos_quartz.py`: sends keyboard and mouse input as Quartz events, and reports a missing Accessibility permission instead of posting silently.
- `ok/device/interaction_methods/macos_post_message.py`: the macOS `PostMessageInteraction`, backed by Quartz events. `post_message.py` only imports it on macOS, so upstream's Windows class stays untouched.
- `ok/util/window_macos.py`: finds the game window and tracks its position, size and focus. Focus is read through the Process Manager, because `NSWorkspace` goes stale without a Cocoa run loop, and activation falls back to System Events.

### Tests and tooling

- `tests/conftest.py`: skips Windows-only test modules on other platforms.
- `tests/qt_helpers.py`: shared Qt test helpers.
- `tests/test_macos_screencapturekit.py`: ScreenCaptureKit capture and its fallback.
- `tests/test_pr2_regressions.py`, `tests/test_runtime_reliability.py`: regression tests for port fixes.
- `pytest.ini`, `.gitignore`.
- `MACOS_PATCHES.md`: this page.

## Changed files

### Guards around Windows-only imports and calls

These modules import `win32api`, `win32gui`, `ctypes.windll`, `winreg` or similar at import time, or call Windows APIs unconditionally. The patch imports them only on Windows and skips or stubs the call elsewhere.

- `ok/child_session/host.py`: the Windows child-session feature is off on macOS, but the Qt UI still imports this module.
- `ok/child_session/win_api.py`: imports `winreg` only on Windows, because the child-session UI imports this module on macOS too.
- `ok/core/screenshot.py`
- `ok/device/capture_methods/bitblt_utils.py`
- `ok/device/capture_methods/browser.py`
- `ok/device/capture_methods/desktop_duplication.py`
- `ok/device/capture_methods/hwnd_window.py`: also uses `window_macos` to find the game window, and `try_resize_to` reads the screen size from `window_macos` on macOS.
- `ok/device/capture_methods/update.py`: also picks the macOS capture method.
- `ok/device/capture_methods/windows_graphics.py`
- `ok/device/interaction_methods/foreground_post_message.py`
- `ok/device/interaction_methods/genshin.py`
- `ok/device/interaction_methods/pydirect.py`
- `ok/notification/messenger_images.py`
- `ok/notification/windows_messenger.py`
- `ok/ui/overlay/win32_gdi.py`
- `ok/ui/qt/MainWindow.py`
- `ok/ui/qt/debug/OverlayWidget.py`: reads the cursor and modifier keys from Qt instead of `win32api`. Upstream skips this off Windows.
- `ok/ui/qt/kit/window.py`
- `ok/ui/qt/tasks/RecordScript.py`: leaves out upstream's Windows-only check, so the script recorder still starts on macOS.
- `ok/ui/qt/tasks/schedule_index_sync.py`
- `ok/util/gpu_driver_settings.py`
- `ok/util/window.py`: selects a macOS back end that serves window discovery and geometry from `window_macos`.
- `ok/util/windows_schedule.py`: Task Scheduler is unavailable, so scheduling is a no-op.

### macOS input

- `ok/device/interaction_methods/post_message.py`: imports `win32*` only on Windows, and swaps in the Quartz class on macOS (see `macos_post_message.py`).
- `ok/device/interaction_methods/pynput.py`: uses native macOS keycodes for the keyboard, checks the input permission for the mouse, and reuses the pressing controller so moves during a hold drag.

### macOS runtime behaviour

- `ok/__init__.py`: skips Windows DPI setup, handles a missing Qt translation catalog.
- `ok/util/process.py`: launches `.app` bundles and game URLs through `open`, and does not ask for admin rights. The single-instance lock is upstream's `flock` version, but a second launch on macOS never terminates the running instance.
- `ok/util/explorer.py`: opens folders in Finder.
- `ok/notification/system.py`: shows system notifications through macOS instead of the Windows tray API.
- `ok/notification/__init__.py`, `ok/notification/manager.py`: use that notifier on macOS too.
- `ok/task/TaskExecutor.py`: accepts 16:10 and similar MacBook aspect ratios for 16:9 games, and tolerates capture methods without `busy_wait`.
- `ok/device/DeviceManager.py`: keeps the `windows` capture config on macOS.
- `ok/device/capture_methods/__init__.py`, `ok/device/interaction_methods/__init__.py`: import the guarded Windows capture and input modules on macOS too, because they carry the macOS classes.
- `ok/ui/qt/about/UpdateCard.py`: an unsupported update check is logged as info, not as an error.

### macOS look and feel

- `ok/ui/qt/kit/theme.py`: system font and Menlo for monospace.
- `ok/ui/qt/util/app.py`: system font, and reuses an existing `QApplication`.
- `ok/ui/qt/kit/inputs.py`: works on PySide6 builds without `labelDrawingMode`.

### Small fixes

- `ok/feature/FeatureSet.py`: removes the deprecated X-AnyLabeling packed exporter.
- `ok/util/collection.py`: matching a saved option also works when the option label has a suffix.
- `ok/task/task.py`: `tr()` works before the app exists.
- `ok/test/__init__.py`: resets globals and the translator between game tests.
- `ok/ui/qt/settings/GlobalConfigTab.py`: properties the game's settings page uses.
- `ok/ui/qt/util/touch_scroll.py`: no error during interpreter shutdown.

### Packaging

- `pyproject.toml`: Windows-only dependencies are limited to Windows, PySide6 and the pyobjc frameworks (including ScreenCaptureKit, and Vision for the Korean Abyss prompt) are added for macOS.
- `setup.py`: the `+macos.1` version.
- `README.md`: notes on the port.

### Tests changed for macOS

- `tests/test_executor_jobs.py`: fixes a timing race that failed on macOS CI.
- `tests/test_task_executor_next_frame.py`: releases the capture lock once `next_frame` is waiting, instead of after a fixed 50 ms that the macOS CI runner sometimes missed.
- `tests/test_kit.py`: avoids a PySide6 crash on macOS when a temporary widget is collected.
- `tests/test_shell.py`: allows for the hidden Windows caption buttons.
- `tests/test_notifications.py`: Windows-only cases are skipped elsewhere.
- `tests/test_gpu_driver_settings.py`: the remote-session test mocks `ctypes.WinDLL` with `create=True`, since macOS's `ctypes` has no `WinDLL`.
