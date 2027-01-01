"""The port keeps its own Mac setup instead of upstream's narrower foreground mode."""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace

from config import config
from src.task.BaseWWTask import BaseWWTask

ROOT = Path(__file__).resolve().parents[1]


class TestMacPortProfile(unittest.TestCase):
    def test_main_does_not_open_upstreams_mac_entry(self):
        tree = ast.parse((ROOT / 'main.py').read_text(encoding='utf-8'))
        modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        self.assertNotIn('src.macos_entry', modules)

    def test_app_config_does_not_select_upstreams_mac_backend(self):
        self.assertIn('windows', config)
        self.assertNotIn('macos', config)
        self.assertNotIn('macos_capture_area', config)

    def test_tasks_do_not_take_the_restricted_mac_path(self):
        for area, expected in (('content', False), ('fullscreen', True)):
            manager = SimpleNamespace(macos_capture_area=area)
            task = SimpleNamespace(executor=SimpleNamespace(device_manager=manager))
            self.assertIs(BaseWWTask.mac_foreground.fget(task), expected)


if __name__ == '__main__':
    unittest.main()
