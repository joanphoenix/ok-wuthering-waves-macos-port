import sys
import time

from ok.device.capture_methods.base import BaseCaptureMethod
from ok.device.interaction_methods.base import BaseInteraction
from ok.device.interaction_methods.drag import perform_drag
from ok.device.interaction_methods.keys import is_mouse_button, get_mouse_button, XBUTTON1
from ok.util.logger import Logger
from ok.util.process import is_admin

logger = Logger.get_logger(__name__)

class PynputInteraction(BaseInteraction):
    KEY_MAP = {
        'lshift': 'shift_l',
        'rshift': 'shift_r',
        'lctrl': 'ctrl_l',
        'rctrl': 'ctrl_r',
        'lalt': 'alt_l',
        'ralt': 'alt_r',
        'lcontrol': 'ctrl_l',
        'rcontrol': 'ctrl_r',
        'return': 'enter',
        'pageup': 'page_up',
        'pagedown': 'page_down',
        'capslock': 'caps_lock',
        'numlock': 'num_lock',
        'scrolllock': 'scroll_lock',
        'printscreen': 'print_screen',
        'windows': 'cmd',
        'win': 'cmd',
        'command': 'cmd',
        'meta': 'cmd'
    }
    BRING_TO_FRONT_COOLDOWN = 0.5
    keep_on_top = False
    _last_bring_to_front = -BRING_TO_FRONT_COOLDOWN

    def __init__(self, capture: BaseCaptureMethod, hwnd_window, keep_on_top=None):
        super().__init__(capture)
        self.hwnd_window = hwnd_window
        self.check_clickable = True
        self._held_keys = {}
        self._held_buttons = {}
        self._native_keyboard = None
        if keep_on_top is None:
            device_manager = getattr(hwnd_window, 'device_manager', None)
            keep_on_top = bool(getattr(device_manager, 'in_child_session', False))
        self.keep_on_top = bool(keep_on_top)
        self._last_bring_to_front = -self.BRING_TO_FRONT_COOLDOWN
        if sys.platform == 'darwin':
            # Pynput Controller() queries Carbon's keyboard layout. Once Cocoa
            # text input is initialized, that query traps on the combat worker.
            # Native game keycodes avoid Carbon entirely, including in web mode.
            from ok.device.interaction_methods.macos_quartz import MacOSQuartzInteraction
            self._native_keyboard = MacOSQuartzInteraction(capture, hwnd_window)
        elif not is_admin():
            logger.error(f"You must be an admin to use PynputInteraction")

    def _ensure_on_top(self):
        if self.hwnd_window is None:
            return False
        if self.hwnd_window.is_foreground():
            return True
        if not getattr(self.hwnd_window, 'exists', True):
            return False
        now = time.monotonic()
        if now - self._last_bring_to_front < self.BRING_TO_FRONT_COOLDOWN:
            return self.hwnd_window.is_foreground()
        self._last_bring_to_front = now
        self.hwnd_window.bring_to_front()
        return self.hwnd_window.is_foreground()

    def clickable(self):
        if self.check_clickable:
            if self.hwnd_window.is_foreground():
                return True
            if self.keep_on_top:
                return self._ensure_on_top()
            return False
        else:
            return True

    def _parse_key(self, key):
        from pynput import keyboard
        if not isinstance(key, str):
            return key
        key_lower = key.lower()
        target_name = self.KEY_MAP.get(key_lower, key_lower)
        try:
            return keyboard.Key[target_name]
        except KeyError:
            return key

    def send_key(self, key, down_time=0.01):
        if not self.clickable():
            logger.error(f"can't click on {key}, because capture is not clickable")
            return

        self.send_key_down(key)
        try:
            time.sleep(down_time)
        finally:
            self.send_key_up(key)

    def send_key_down(self, key):
        if not self.clickable():
            logger.error(f"can't click on {key}, because capture is not clickable")
            return

        if self._native_keyboard is not None:
            self._native_keyboard.send_key_down(key)
            return
        from pynput import keyboard
        controller = keyboard.Controller()
        parsed_key = self._parse_key(str(key))
        controller.press(parsed_key)
        self._held_keys[parsed_key] = controller

    def send_key_up(self, key):
        if self._native_keyboard is not None:
            self._native_keyboard.send_key_up(key)
            return
        from pynput import keyboard
        parsed_key = self._parse_key(str(key))
        controller = self._held_keys.get(parsed_key)
        if controller is None:
            controller = keyboard.Controller()
        controller.release(parsed_key)
        self._held_keys.pop(parsed_key, None)

    def on_destroy(self):
        # Releases must remain possible after focus loss and task cancellation.
        if self._native_keyboard is not None:
            self._native_keyboard.on_destroy()
        for held in (self._held_keys, self._held_buttons):
            for value, controller in tuple(held.items()):
                try:
                    controller.release(value)
                    held.pop(value, None)
                except Exception as error:
                    logger.error(f'Could not release held input {value}: {error}')

    def scroll(self, x, y, scroll_amount):
        if not self.clickable():
            return
        if scroll_amount < 0:
            sign = -1
        elif scroll_amount > 0:
            sign = 1
        else:
            sign = 0
        logger.debug(f'pynput do_scroll {x}, {y}, {scroll_amount}')
        self.move(x, y)
        time.sleep(0.001)

        controller = self._new_mouse_controller()
        for i in range(abs(scroll_amount)):
            if not self.clickable():
                self.on_destroy()
                return
            controller.scroll(0, sign)
            time.sleep(0.001)
        time.sleep(0.02)

    def move(self, x, y):
        if not self.clickable():
            return

        abs_x, abs_y = self.capture.get_abs_cords(x, y)
        # pynput's macOS controller emits drag events only for a button it
        # pressed itself, so moves during a hold must reuse that controller.
        controller = next(iter(self._held_buttons.values()), None) or self._new_mouse_controller()
        controller.position = (abs_x, abs_y)

    def swipe(self, x1, y1, x2, y2, duration, settle_time=0):
        """Drag with the left button; duration in milliseconds. See interaction_methods.drag."""
        from pynput import mouse
        if not self.clickable():
            logger.info("window in background, not swipeable")
            return
        controller = self._new_mouse_controller()

        def move(x, y):
            controller.position = self.capture.get_abs_cords(x, y)

        def down(x, y):
            controller.press(mouse.Button.left)
            self._held_buttons[mouse.Button.left] = controller

        # mouse_up releases the held button even if the drag is cut short.
        perform_drag(x1, y1, x2, y2, duration / 1000, settle_time=settle_time, move_held=move,
                     down=down, up=lambda x, y: self.mouse_up())

    def click(self, x=-1, y=-1, move_back=False, name=None, down_time=0.01, move=False, key="left"):
        from pynput import mouse
        super().click(x, y, name=name)
        if not self.clickable():
            logger.info(f"window in background, not clickable")
            return

        controller = self._new_mouse_controller()
        current_pos = None
        if move_back:
            current_pos = controller.position

        if x != -1 and y != -1:
            abs_x, abs_y = self.capture.get_abs_cords(x, y)
            logger.info(f"left_click {abs_x, abs_y}")
            controller.position = (abs_x, abs_y)
            time.sleep(0.02)

        button = self.get_mouse_button(key)
        if not self.clickable():
            return
        controller.press(button)
        self._held_buttons[button] = controller
        try:
            time.sleep(down_time)
        finally:
            self.mouse_up(key)
            if current_pos is not None and self.clickable():
                controller.position = current_pos

    def mouse_down(self, x=-1, y=-1, name=None, key="left"):
        from pynput import mouse
        if not self.clickable():
            logger.info(f"window in background, not clickable")
            return

        controller = self._new_mouse_controller()
        if x != -1 and y != -1:
            abs_x, abs_y = self.capture.get_abs_cords(x, y)
            logger.info(f"mouse_down {abs_x, abs_y}")
            controller.position = (abs_x, abs_y)
            time.sleep(0.02)

        if not self.clickable():
            return
        button = self.get_mouse_button(key)
        controller.press(button)
        self._held_buttons[button] = controller

    def get_mouse_button(self, key):
        from pynput import mouse
        if key == "right":
            return mouse.Button.right
        if key == "middle":
            return mouse.Button.middle
        return mouse.Button.left

    def _new_mouse_controller(self):
        if self._native_keyboard is not None:
            self._native_keyboard._require_input_permission()
        from pynput import mouse
        return mouse.Controller()

    def mouse_up(self, key="left"):
        from pynput import mouse
        button = self.get_mouse_button(key)
        controller = self._held_buttons.get(button)
        if controller is None:
            controller = mouse.Controller()
        controller.release(button)
        self._held_buttons.pop(button, None)

    def should_capture(self):
        # In a child session the game is raised right before input (clickable), not to take a
        # frame: WGC and BitBlt_RenderFull capture it while another window covers it, so the user
        # can work in the app's own window while tasks only watch the screen.
        if self.keep_on_top and not getattr(self.capture, 'foreground_only', False):
            return True
        return self.clickable()

    def on_run(self):
        self.hwnd_window.bring_to_front()
