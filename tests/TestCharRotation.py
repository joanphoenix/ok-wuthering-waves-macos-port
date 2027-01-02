import unittest
from unittest.mock import MagicMock, patch

from src.char.Anna import Anna
from src.char.Augusta import Augusta
from src.char.Cantarella import Cantarella
from src.char.Phrolova import Phrolova
from src.char.BaseChar import SwitchPriority
from src.char.Camellya import Camellya
from src.char.Denia import Denia
from src.char.Galbrena import Galbrena
from src.char.Iuno import Iuno
from src.char.Jinhsi import Jinhsi
from src.char.Lucilla import Lucilla
from src.char.Lupa import Lupa
from src.char.Luhesi import Luhesi
from src.char.Mornye import Mornye
from src.char.Qingxiao import Qingxiao
from src.char.Roccia import Roccia
from src.char.ShoreKeeper import ShoreKeeper
from src.char.Suisui import Suisui
from src.char.team_order import fill_concerto, jinhsi_supports_can_fill
from src.char.YangYangSp import YangYangSp
from src.char.Zani import Zani
from src.char.Phoebe import Phoebe
from src.char.Zhezhi import Zhezhi
from src.Labels import Labels


class TestCharRotation(unittest.TestCase):
    def test_suisui_tries_liberation_before_leaving_after_e(self):
        suisui = Suisui.__new__(Suisui)
        suisui.task = MagicMock()
        suisui.should_heavy = False
        suisui.has_intro = False
        suisui.time_elapsed_accounting_for_freeze = lambda start: 0
        suisui.forte3_available = lambda: False
        suisui.forte2_available = lambda: False
        suisui.cycle_start = MagicMock()
        suisui.try_e = lambda: True
        suisui.click_liberation = MagicMock()
        suisui.perform_forte3_rotation()
        suisui.click_liberation.assert_called_once_with(wait_if_cd_ready=0)

    def test_suisui_uses_the_special_e_during_an_intro_visit_and_liberation_on_timeout(self):
        suisui = Suisui.__new__(Suisui)
        suisui.task = MagicMock()
        suisui.logger = MagicMock()
        suisui.should_heavy = False
        suisui.has_intro = True
        suisui.time_elapsed_accounting_for_freeze = MagicMock(side_effect=[0, 0, Suisui.FORTE_TIMEOUT + 1])
        suisui.forte3_available = lambda: False
        suisui.forte2_available = lambda: False
        suisui.cycle_start = suisui.click = suisui.cycle_sleep = MagicMock()
        suisui.try_e = MagicMock(return_value=True)
        suisui.click_liberation = MagicMock()
        suisui.perform_forte3_rotation()
        self.assertEqual(2, suisui.try_e.call_count)
        suisui.click_liberation.assert_called_once_with(wait_if_cd_ready=0)

    def test_lucilla_casts_liberation_filled_by_the_last_charge(self):
        lucilla = Lucilla.__new__(Lucilla)
        lucilla.task = MagicMock()
        lucilla.sleep = MagicMock()
        clock = [0.0]

        def charge():
            clock[0] = Lucilla.CHARGE_TIME_OUT + 1
            lucilla.liberation_available = lambda: True

        lucilla.liberation_available = lambda: False
        lucilla.energy_full = lambda: False
        lucilla.task.get_cd.return_value = 0
        lucilla.charge_once = charge
        lucilla.echo_available = lambda: False
        lucilla.perform_liberation = MagicMock()
        lucilla.switch_next_char = MagicMock()
        with patch('src.char.Lucilla.time.time', lambda: clock[0]):
            self.assertTrue(lucilla.perform_combat())
        lucilla.perform_liberation.assert_called_once()

    def test_anna_rechecks_liberation_before_leaving(self):
        anna = Anna.__new__(Anna)
        anna.has_intro = False
        anna.click_echo = MagicMock()
        anna.enter_phantom = lambda: False
        calls = MagicMock()
        anna.click_liberation = calls.liberation
        anna.switch_next_char = calls.switch
        anna.do_perform()
        self.assertEqual(['liberation', 'liberation', 'switch'], [c[0] for c in calls.mock_calls])

    def test_mornye_does_not_press_liberation_blind_while_airborne(self):
        mornye = Mornye.__new__(Mornye)
        mornye.logger = MagicMock()
        mornye.on_air = MagicMock(side_effect=[True, False, False])
        mornye.detect_elbow_strike = lambda: False
        mornye.click_liberation = MagicMock()
        mornye.click_resonance = MagicMock()
        mornye.click = MagicMock()
        mornye.sleep = MagicMock()
        mornye.on_air_actions()
        mornye.click_liberation.assert_called_once_with(wait_if_cd_ready=0)

    def test_qingxiao_leaves_the_intro_to_a_teammate_whose_buff_is_missing(self):
        qingxiao = Qingxiao.__new__(Qingxiao)
        current, third = MagicMock(), MagicMock()
        qingxiao.task = MagicMock(chars=[current, third, qingxiao])
        third.has_buff.return_value = False
        self.assertEqual(SwitchPriority.NO, qingxiao.get_switch_priority(current, has_intro=True))
        third.has_buff.return_value = True
        current.has_buff.return_value = False  # its Outro buff starts with this switch
        with patch('src.char.BaseChar.BaseChar.get_switch_priority', return_value=SwitchPriority.NORMAL):
            self.assertEqual(SwitchPriority.NORMAL, qingxiao.get_switch_priority(current, has_intro=True))

    def test_yangyang_e_needs_a_lit_icon_not_just_no_cooldown(self):
        yangyang = YangYangSp.__new__(YangYangSp)
        yangyang.available = MagicMock(return_value=None)
        self.assertFalse(yangyang.resonance_available())
        yangyang.available.assert_called_once_with('resonance')

    def test_qingxiao_waits_for_an_intro_after_a_short_visit(self):
        qingxiao = Qingxiao.__new__(Qingxiao)
        qingxiao.task = MagicMock(chars=[qingxiao])
        qingxiao.last_short_visit = 1
        elapsed = [2]
        qingxiao.time_elapsed_accounting_for_freeze = lambda start: elapsed[0]
        with patch('src.char.BaseChar.BaseChar.get_switch_priority', return_value=SwitchPriority.NORMAL):
            self.assertEqual(SwitchPriority.NO, qingxiao.get_switch_priority(has_intro=False))
            self.assertEqual(SwitchPriority.NORMAL, qingxiao.get_switch_priority(has_intro=True))
            elapsed[0] = Qingxiao.SHORT_VISIT_LOCKOUT + 1
            self.assertEqual(SwitchPriority.NORMAL, qingxiao.get_switch_priority(has_intro=False))

    def test_qingxiao_team_switches_mornye_denia_qingxiao(self):
        task = MagicMock()
        team = [Mornye.__new__(Mornye), Denia.__new__(Denia), Qingxiao.__new__(Qingxiao)]
        task.chars = team
        for char in team:
            char.task = task
        for current, expected in zip(team, team[1:] + team[:1]):
            for has_intro in (False, True):
                chosen = [char for char in team if char is not current
                          and char.get_switch_priority(current, has_intro=has_intro) > SwitchPriority.NO]
                self.assertEqual([expected], chosen)

    def test_denia_stays_for_her_outro_only_in_the_qingxiao_team(self):
        for team in (False, True):
            denia = Denia.__new__(Denia)
            denia.task = MagicMock(chars=[denia] + ([Mornye.__new__(Mornye), Qingxiao.__new__(Qingxiao)]
                                                    if team else []))
            denia.has_intro = denia.lib_1_casted = False
            denia.lib_2 = -1
            clock = [0.0]
            denia.time_elapsed_accounting_for_freeze = lambda start: clock[0]
            denia.cycle_start = MagicMock()
            denia.cycle_sleep = lambda: clock.__setitem__(0, clock[0] + 1)
            denia.click_resonance = lambda: (False,)
            denia.liberation_available = lambda: False
            denia.is_con_full = lambda: clock[0] >= 3
            denia.click = MagicMock()
            denia.switch_next_char = MagicMock()
            denia.do_perform()
            self.assertEqual(3 if team else 2, denia.click.call_count)
            denia.switch_next_char.assert_called_once()

    def test_qingxiao_casts_liberation_when_the_time_limit_falls_on_her_second_heavy(self):
        qingxiao = Qingxiao.__new__(Qingxiao)
        qingxiao.task = MagicMock()
        qingxiao.has_intro = True
        qingxiao.has_all_buff = lambda: True
        qingxiao.time_elapsed_accounting_for_freeze = lambda start: Qingxiao.ROTATION_TIMEOUT + 1
        qingxiao.handle_heavy = lambda: Labels.qingxiao_h2
        qingxiao.liberation_available = lambda: True
        qingxiao.click_liberation = MagicMock()
        qingxiao.click_echo = qingxiao.switch_next_char = MagicMock()
        qingxiao.do_perform()
        qingxiao.click_liberation.assert_called_once()

    def test_mornye_fills_concerto_before_leaving_a_linnai_team(self):
        for has_linnai, attacks in ((True, 2), (False, 0)):
            mornye = Mornye.__new__(Mornye)
            mornye.task = MagicMock(chars=[mornye])
            mornye.task.has_char.return_value = has_linnai
            mornye.is_con_full = MagicMock(side_effect=[False, False, True])
            mornye.time_elapsed_accounting_for_freeze = lambda start: 0
            mornye.click_resonance = lambda: (False,)
            mornye.click = MagicMock()
            mornye.click_liberation = mornye.sleep = MagicMock()
            with patch('src.char.BaseChar.BaseChar.switch_next_char') as switch:
                mornye.switch_next_char()
            self.assertEqual(attacks, mornye.click.call_count)
            switch.assert_called_once()

    def test_liberation_is_followed_when_cooldown_shows_before_the_hud_hides(self):
        char = Suisui.__new__(Suisui)
        char.task = MagicMock(use_liberation=True, in_liberation=False)
        char.logger = MagicMock()
        char.liberation_available = lambda: False
        char.has_cd = MagicMock(side_effect=[False, True, True])
        char.send_liberation_key = char.add_freeze_duration = char.record_liberation_use = MagicMock()
        char.task.wait_until.side_effect = [False, True]
        char.task.in_team.side_effect = [(False,), (True,)]
        self.assertTrue(char.click_liberation(wait_if_cd_ready=1))

    def test_augusta_team_switches_shorekeeper_iuno_augusta_and_fills_concerto(self):
        task = MagicMock()
        team = [ShoreKeeper.__new__(ShoreKeeper), Iuno.__new__(Iuno), Augusta.__new__(Augusta)]
        task.chars = team
        for char in team:
            char.task = task
        for current, expected in zip(team, team[1:] + team[:1]):
            chosen = [char for char in team if char is not current
                      and char.get_switch_priority(current, has_intro=True) > SwitchPriority.NO]
            self.assertEqual([expected], chosen)
        for char, liberation in zip(team, (True, True, False)):
            char.is_con_full = MagicMock(side_effect=[False, True, True])
            char.time_elapsed_accounting_for_freeze = lambda start: 0
            char.click_resonance = lambda: (False,)
            char.click = char.sleep = char.click_liberation = MagicMock()
            char.click_liberation = MagicMock()
            with patch('src.char.BaseChar.BaseChar.switch_next_char'):
                char.switch_next_char()
            self.assertEqual(liberation, char.click_liberation.called)

    def test_galbrena_team_switches_shorekeeper_lupa_galbrena_and_fills_concerto(self):
        team = [ShoreKeeper.__new__(ShoreKeeper), Lupa.__new__(Lupa), Galbrena.__new__(Galbrena)]
        task = MagicMock(chars=team)
        for char in team:
            char.task = task
        for current, expected in zip(team, team[1:] + team[:1]):
            chosen = [char for char in team if char is not current
                      and char.get_switch_priority(current, has_intro=True) > SwitchPriority.NO]
            self.assertEqual([expected], chosen)
        for char in team:
            char.is_con_full = MagicMock(side_effect=[False, True, True])
            char.time_elapsed_accounting_for_freeze = lambda start: 0
            char.click_resonance = lambda: (False,)
            char.click = char.sleep = MagicMock()
            char.click_liberation = MagicMock()
            with patch('src.char.BaseChar.BaseChar.switch_next_char'):
                char.switch_next_char()
            self.assertTrue(char.click_liberation.called)

    def test_camellya_team_switches_shorekeeper_roccia_camellya_and_fills_concerto(self):
        team = [ShoreKeeper.__new__(ShoreKeeper), Roccia.__new__(Roccia), Camellya.__new__(Camellya)]
        task = MagicMock(chars=team)
        for char in team:
            char.task = task
        for current, expected in zip(team, team[1:] + team[:1]):
            chosen = [char for char in team if char is not current
                      and char.get_switch_priority(current, has_intro=True) > SwitchPriority.NO]
            self.assertEqual([expected], chosen)
        for char in team:
            char.is_con_full = MagicMock(side_effect=[False, True, True])
            char.time_elapsed_accounting_for_freeze = lambda start: 0
            char.click_resonance = lambda: (False,)
            char.click = char.sleep = MagicMock()
            char.click_liberation = MagicMock()
            with patch('src.char.BaseChar.BaseChar.switch_next_char'):
                char.switch_next_char()
            self.assertTrue(char.click_liberation.called)

    def test_jinhsi_supports_stop_filling_sooner_than_other_teams(self):
        for team, calls in (([ShoreKeeper, Zhezhi, Jinhsi], 0), ([ShoreKeeper, Cantarella, Phrolova], 1)):
            task = MagicMock(chars=[cls.__new__(cls) for cls in team])
            char = task.chars[0]
            char.task = task
            char.is_con_full = MagicMock(side_effect=[False, True])
            char.time_elapsed_accounting_for_freeze = lambda start: 6
            char.click_resonance = MagicMock(return_value=(False,))
            char.click = char.sleep = char.click_liberation = MagicMock()
            fill_concerto(char)
            self.assertEqual(calls, char.click_resonance.call_count)

    def test_a_hit_gives_the_concerto_fill_more_time(self):
        for hit, calls in ((True, 2), (False, 1)):
            task = MagicMock(chars=[cls.__new__(cls) for cls in (ShoreKeeper, Zhezhi, Jinhsi)])
            task.was_hit = MagicMock(return_value=hit)
            char = task.chars[0]
            char.task = task
            char.logger = MagicMock()
            char.is_con_full = MagicMock(side_effect=[False, False, True])
            char.time_elapsed_accounting_for_freeze = MagicMock(side_effect=[0, 6])
            char.click_resonance = MagicMock(return_value=(False,))
            char.click = char.sleep = char.click_liberation = MagicMock()
            fill_concerto(char)
            self.assertEqual(calls, char.click_resonance.call_count)

    def test_zani_stays_until_her_second_liberation(self):
        task = MagicMock(chars=[cls.__new__(cls) for cls in (ShoreKeeper, Phoebe, Zani)])
        zani = task.chars[2]
        zani.task = task
        zani.in_liberation = True
        zani.time_elapsed_accounting_for_freeze = lambda start: 0
        zani.should_end_liberation = MagicMock(side_effect=[False, False, True])
        zani.nightfall_combo = MagicMock()
        zani.click_liber2 = MagicMock(side_effect=lambda: setattr(zani, 'in_liberation', False))
        with patch('src.char.BaseChar.BaseChar.switch_next_char') as switch:
            zani.switch_next_char()
        self.assertEqual(2, zani.nightfall_combo.call_count)
        zani.click_liber2.assert_called_once()
        switch.assert_called_once()

    def test_phrolova_team_healers_fill_concerto_before_leaving(self):
        team = [ShoreKeeper.__new__(ShoreKeeper), Cantarella.__new__(Cantarella), Phrolova.__new__(Phrolova)]
        task = MagicMock(chars=team)
        for char in team[:2]:
            char.task = task
            char.is_con_full = MagicMock(side_effect=[False, True, True])
            char.time_elapsed_accounting_for_freeze = lambda start: 0
            char.click_resonance = lambda: (False,)
            char.click = char.sleep = char.click_liberation = MagicMock()
            with patch('src.char.BaseChar.BaseChar.switch_next_char'):
                char.switch_next_char()
            self.assertTrue(char.click_liberation.called)

    def test_luhesi_team_switches_mornye_denia_luhesi(self):
        team = [Mornye.__new__(Mornye), Denia.__new__(Denia), Luhesi.__new__(Luhesi)]
        task = MagicMock(chars=team)
        for char in team:
            char.task = task
        for current, expected in zip(team, team[1:] + team[:1]):
            chosen = [char for char in team if char is not current
                      and char.get_switch_priority(current, has_intro=False) > SwitchPriority.NO]
            self.assertEqual([expected], chosen)

    def test_jinhsi_supports_fill_concerto_only_while_no_incarnation_is_pending(self):
        jinhsi = Jinhsi.__new__(Jinhsi)
        task = MagicMock(chars=[ShoreKeeper.__new__(ShoreKeeper), Zhezhi.__new__(Zhezhi), jinhsi])
        jinhsi.incarnation = jinhsi.incarnation_cd = False
        self.assertTrue(jinhsi_supports_can_fill(task))
        jinhsi.incarnation = True
        self.assertFalse(jinhsi_supports_can_fill(task))


if __name__ == '__main__':
    unittest.main()
