import time
import unittest
from unittest.mock import MagicMock

import numpy as np

from src.combat.CombatCheck import CombatCheck
from src.task.BaseCombatTask import BaseCombatTask
from src.task.BaseWWTask import isolate_dim_text_to_black, isolate_white_text_to_black


class TestCooldownTextFilter(unittest.TestCase):
    def test_yellow_ring_is_not_text(self):
        image = np.array([[[255, 255, 255], [120, 250, 255], [137, 137, 137], [40, 40, 40]]], dtype=np.uint8)
        bright = isolate_white_text_to_black(image)[0, :, 0].tolist()
        dim = isolate_dim_text_to_black(image)[0, :, 0].tolist()
        self.assertEqual([0, 255, 255, 255], bright)
        self.assertEqual([0, 255, 0, 255], dim)


class TestDownedCharacter(unittest.TestCase):
    def test_downed_character_is_not_a_switch_target(self):
        task = BaseCombatTask.__new__(BaseCombatTask)
        current, downed = MagicMock(), MagicMock(is_down=True)
        task.chars = [current, downed]
        self.assertIs(current, task._choose_switch_target(current, False))

    def test_revive_dialog_while_switching_skips_that_character(self):
        task = BaseCombatTask.__new__(BaseCombatTask)
        current, downed, other = MagicMock(index=0), MagicMock(index=1), MagicMock(index=2)
        current.last_switch_time = 0
        downed.wait_switch.return_value = other.wait_switch.return_value = False
        task._choose_switch_target = MagicMock(side_effect=[downed, other])
        for name in ('update_lib_portrait_icon', 'check_combat', 'next_frame', 'send_key', 'sleep', 'click',
                     'log_debug', 'close_revive_popup', 'add_freeze_duration', '_record_switch_chain'):
            setattr(task, name, MagicMock())
        task.find_one = MagicMock(return_value=True)
        task.switch_char_time_out = 5
        task.in_team = MagicMock(side_effect=[(True, 0, 3), (False, -1, 0), (False, -1, 0), (True, 2, 3)])
        task.switch_next_char(current, free_intro=True)
        task.close_revive_popup.assert_called_once()
        self.assertIs(True, downed.is_down)
        self.assertTrue(other.is_current_char)


class TestConcertoTopUp(unittest.TestCase):
    def test_almost_full_concerto_is_filled_before_switching(self):
        for first, attacks in ((0.96, 1), (0.5, 0)):
            task = BaseCombatTask.__new__(BaseCombatTask)
            current = MagicMock()
            current.get_current_con.side_effect = [first, first, 1] if attacks else [first]
            task.update_lib_portrait_icon = task.sleep = task.next_frame = MagicMock()
            task._choose_switch_target = MagicMock(return_value=current)
            task.switch_next_char(current)
            self.assertEqual(attacks + 1, current.continues_normal_attack.call_count)
            task._choose_switch_target.assert_called_once_with(current, bool(attacks), target_low_con=False)


class TestCinematicDuringRetarget(unittest.TestCase):
    def make_task(self, results):
        task = CombatCheck.__new__(CombatCheck)
        answers = iter(results)

        def retarget(timeout, check_health):
            found, hidden = next(answers)
            task._hud_hidden_in_retarget = task._hud_hidden_in_retarget or hidden
            return found

        task._retarget = retarget
        task.target_visible = lambda: False
        task.in_team = lambda: (True, 0, 3)
        return task

    def test_a_hidden_hud_counts_only_right_after_a_liberation_or_intro(self):
        for started, expected in ((time.time(), True), (0, False)):
            task = CombatCheck.__new__(CombatCheck)
            task.last_cinematic_start = started
            task._hud_hidden_in_retarget = False
            task.is_browser = lambda: False
            task.middle_click = lambda **kwargs: False
            task.next_frame = lambda: None
            task.target_visible = lambda: False
            task.in_team = lambda: (False, -1, 1)
            self.assertFalse(task._retarget(0.01, False))
            self.assertEqual(expected, task._hud_hidden_in_retarget)

    def test_retarget_runs_again_after_the_hud_was_hidden(self):
        self.assertTrue(self.make_task([(False, True), (True, False)]).target_enemy(time_out=3))

    def test_lost_target_with_the_hud_visible_stays_lost(self):
        self.assertFalse(self.make_task([(False, False)]).target_enemy(time_out=3))

if __name__ == '__main__':
    unittest.main()
