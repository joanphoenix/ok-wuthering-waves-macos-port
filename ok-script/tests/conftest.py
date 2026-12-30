"""Port-owned pytest configuration for the vendored ok-script tests.

The upstream suite targets Windows. Listing the Windows-only cases here keeps
the upstream test files byte-identical, so vendored merges stay conflict-free
while the suite can still run green on macOS.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

# Tests that drive Win32-only behaviour: Windows Graphics Capture selection,
# ``start``/``os.startfile`` launching, ``ctypes.windll`` window styling, and
# emulator paths resolved with Windows path semantics, and cloud-game browser
# geometry, which walks Chrome's Win32 child windows, and the GUI/console
# instance handoff, which matches python.exe/pythonw.exe pairs on Windows paths.
WINDOWS_ONLY = (
    "test_capture_update.py::TestCaptureUpdate::test_failed_wgc_start_is_cached_closed_and_falls_back",
    "test_capture_update.py::TestCaptureUpdate::test_busy_wgc_stays_selected_without_fallback_or_failure_cache",
    "test_capture_update.py::TestCaptureUpdate::test_wgc_hdr_fallback_requires_windows_hdr_and_auto_hdr",
    "test_capture_update.py::TestCaptureUpdate::test_preferred_wgc_hdr_is_used_without_hdr_checks",
    "test_device_manager.py::TestEmulatorWindowExe::test_resolves_mumu_12_instance_window",
    "test_device_manager.py::TestEmulatorWindowExe::test_resolves_mumu_15_instance_window",
    "test_process.py::TestProcessExecute::test_execute_can_use_os_startfile_when_configured",
    "test_process.py::TestProcessExecute::test_execute_uses_windows_start_command_by_default",
    "test_web_server.py::test_native_resize_handle_is_invisible_but_not_click_through",
    "test_web_server.py::test_rounded_window_region_tracks_native_window_size",
    "test_web_server.py::test_winforms_drag_move_uses_zero_size_with_nosize_flag",
    "test_process_mutex.py::TestProcessMutexMatching::test_virtual_environment_redirector_matches_its_command_line_interpreter",
    "test_process_mutex.py::TestGuiConsoleHandoff::test_gui_replaces_recorded_console_with_different_entry_script",
    "test_process_mutex.py::TestGuiConsoleHandoff::test_legacy_console_pid_marker_is_supported",
    "test_process_mutex.py::TestGuiConsoleHandoff::test_only_the_verified_console_owner_is_killed",
    "test_browser_geometry.py::TestBrowserGeometry::test_window_grows_to_fit_viewport_below_infobar_without_moving",
    "test_browser_geometry.py::TestBrowserGeometry::test_fitting_viewport_does_not_resize",
    "test_browser_geometry.py::TestBrowserGeometry::test_absolute_coordinates_include_native_client_border",
    "test_browser_geometry.py::TestBrowserGeometry::test_renderer_bounds_skip_hidden_windows_and_browser_controls",
    "test_browser_geometry.py::TestBrowserGeometry::test_crop_uses_renderer_origin_instead_of_assuming_symmetric_borders",
    "test_browser_geometry.py::TestBrowserGeometry::test_clipped_viewport_is_rejected_instead_of_shifting_crop_up",
    # ok-script 3.0.23 builds the overlay only on Windows (it is a Win32 GDI
    # window); on macOS the overlay was never drawn.
    "test_overlay_lifecycle.py::test_blur_initializes_overlay_without_debug_boxes",
    "test_overlay_lifecycle.py::test_blur_event_creates_overlay_after_live_setting_change",
    "test_overlay_lifecycle.py::test_queued_blur_reaches_overlay_created_by_earlier_window_event",
    "test_overlay_lifecycle.py::test_window_update_creates_overlay_only_when_enabled",
    "test_overlay_lifecycle.py::test_disabling_debug_boxes_preserves_active_blur",
    "test_overlay_lifecycle.py::test_clearing_last_blur_hides_and_keeps_shared_window",
    "test_overlay_lifecycle.py::test_explicit_overlay_request_supports_custom_only_drawing",
    "test_overlay_lifecycle.py::test_queued_stale_window_event_does_not_overwrite_new_source",
    "test_overlay_lifecycle.py::test_on_closed_clears_matching_overlay_and_prevents_rebuild_after_exit",
    "test_overlay_lifecycle.py::test_stopping_overlay_releases_lock_before_calling_close",
    "test_runtime_startup.py::test_headless_task_completion_stops_overlay_and_disconnects_events",
    # Windows Auto HDR and GPU driver post-processing checks run only on Windows.
    "test_start_controller.py::TestStartController::test_auto_hdr_error_is_translated_and_does_not_block_startup",
    "test_start_controller.py::TestStartController::test_gpu_driver_warning_identifies_each_enabled_vendor_feature",
    "test_start_controller.py::TestStartController::test_auto_hdr_alert_depends_on_active_capture_even_after_fallback",
    "test_start_controller.py::TestStartController::test_auto_hdr_disabled_unknown_and_failed_checks_do_not_alert",
    # QQ desktop automation drives the Windows QQ client through Win32 messages.
    "test_notifications.py::test_manager_uses_context_menu_images_for_qq",
    # ok-script 3.0.27 native DXGI and BitBlt capture fallbacks patch pywin32
    # calls (Windows capture methods).
    "test_native_desktop.py::test_desktop_dxgi_bgr_and_fallback",
    "test_native_desktop.py::test_bitblt_retries_native_after_backoff",
    # ok-script 3.0.27 borderless resize hides the Win32 title bar and reads the
    # screen size with win32api.GetSystemMetrics. On macOS hide_title_bar is a
    # no-op and the screen size comes from window_macos.
    "test_hwnd_borderless_resize.py::TestBorderlessResize::test_a_framed_size_later_in_the_list_wins_over_borderless",
    "test_hwnd_borderless_resize.py::TestBorderlessResize::test_framed_size_after_borderless_restores_the_old_style",
    "test_hwnd_borderless_resize.py::TestBorderlessResize::test_full_height_size_hides_the_title_bar",
    "test_hwnd_borderless_resize.py::TestBorderlessResize::test_size_larger_than_the_screen_fails",
    "test_hwnd_borderless_resize.py::TestBorderlessResize::test_size_that_fits_with_frame_keeps_the_title_bar",
)

# Emulator capture imports adbutils, which only the optional ``adb`` extra installs.
NEEDS_ADBUTILS = (
    "test_nemu_ipc_capture.py::TestNemuIpcCaptureMethod::test_first_capture_initializes_then_uses_screenshot",
)
# Modules that import adbutils while being collected.
NEEDS_ADBUTILS_MODULES = (
    "test_nemu_ipc_capture.py",
)

# These modules import pywin32 at module level, so they cannot be collected
# off Windows. They cover the Win32 PostMessage path, which the macOS port
# replaces with Quartz input.
WINDOWS_ONLY_MODULES = (
    "test_child_session.py",
    "test_mouse_buttons.py",
    "test_post_message_activation.py",
    "test_windows_graphics_hdr.py",
    # ok-script 3.0.27: Windows audio session muting (comtypes/pycaw) and Win32
    # overlay window discovery.
    "test_hwnd_mute.py",
    "test_win32_window_overlays.py",
)

# These modules import tests/browser_edge_helpers.py, which the ok-script sdist
# does not ship. They drive Microsoft Edge for the cloud-game browser device,
# which ok-script only offers on Windows.
NEEDS_EDGE_HELPERS_MODULES = (
    "test_browser_audio_edge.py",
    "test_browser_input_edge.py",
    "test_browser_pointer_lock_edge.py",
    "test_browser_webrtc_edge.py",
)

collect_ignore = []
if sys.platform != "win32":
    collect_ignore.extend(WINDOWS_ONLY_MODULES)
if importlib.util.find_spec("adbutils") is None:
    collect_ignore.extend(NEEDS_ADBUTILS_MODULES)
if not (Path(__file__).parent / "browser_edge_helpers.py").exists():
    collect_ignore.extend(NEEDS_EDGE_HELPERS_MODULES)


def pytest_collection_modifyitems(items):
    windows = sys.platform == "win32"
    has_adbutils = importlib.util.find_spec("adbutils") is not None
    for item in items:
        if not windows and item.nodeid.endswith(WINDOWS_ONLY):
            item.add_marker(pytest.mark.skip(reason="exercises Windows-only behaviour"))
        elif not has_adbutils and item.nodeid.endswith(NEEDS_ADBUTILS):
            item.add_marker(pytest.mark.skip(reason="needs the optional adb extra (adbutils)"))
