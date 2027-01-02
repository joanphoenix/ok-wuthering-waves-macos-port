"""Fixed switch order for teams whose supports hand their Outro buff to one main DPS."""
import time

from src.char.BaseChar import SwitchPriority

QINGXIAO_TEAM = ('Mornye', 'Denia', 'Qingxiao')
LUHESI_TEAM = ('Mornye', 'Denia', 'Luhesi')
AUGUSTA_TEAM = ('ShoreKeeper', 'Iuno', 'Augusta')
GALBRENA_TEAM = ('ShoreKeeper', 'Lupa', 'Galbrena')
CAMELLYA_TEAM = ('ShoreKeeper', 'Roccia', 'Camellya')
# No fixed order here: Zani stays on field for her whole Liberation.
ZANI_TEAM = ('ShoreKeeper', 'Phoebe', 'Zani')
# No fixed order here: Phrolova keeps her own lockout after Liberation.
PHROLOVA_TEAM = ('ShoreKeeper', 'Cantarella', 'Phrolova')
# No fixed order here either: Jinhsi asks to come back when her Incarnation is pending.
JINHSI_TEAM = ('ShoreKeeper', 'Zhezhi', 'Jinhsi')
# Longest a character keeps attacking to fill concerto before leaving anyway.
FILL_TIMEOUT = 12
# Jinhsi's supports stayed 12 s and still left short of full, which slowed the fight.
JINHSI_FILL_TIMEOUT = 5
# A hit can cut a skill short, so a character that was hit gets this much longer to fill concerto.
HIT_EXTRA_TIME = 4


def is_team(task, order):
    return {type(char).__name__ for char in getattr(task, 'chars', []) if char} == set(order)


def is_mornye_denia_team(task):
    return is_team(task, QINGXIAO_TEAM) or is_team(task, LUHESI_TEAM)


def team_priority(char, current_char):
    """Return the switch priority inside an ordered team, or None to use the usual rules."""
    if current_char is None or current_char is char:
        return None
    order = next((order for order in (QINGXIAO_TEAM, LUHESI_TEAM, AUGUSTA_TEAM, GALBRENA_TEAM, CAMELLYA_TEAM)
                  if is_team(char.task, order)), None)
    if order is None or any(getattr(teammate, 'is_down', False) is True for teammate in char.task.chars if teammate):
        return None
    next_name = order[(order.index(type(current_char).__name__) + 1) % len(order)]
    return SwitchPriority.NORMAL if type(char).__name__ == next_name else SwitchPriority.NO


def jinhsi_supports_can_fill(task):
    """True in the Jinhsi team while she is not waiting to use her Incarnation."""
    if not is_team(task, JINHSI_TEAM):
        return False
    jinhsi = next(char for char in task.chars if type(char).__name__ == 'Jinhsi')
    return not (jinhsi.incarnation or jinhsi.incarnation_cd)


def fill_concerto(char, liberation=True):
    """Keep attacking until the Outro is ready, for at most FILL_TIMEOUT seconds."""
    start = time.time()
    timeout = JINHSI_FILL_TIMEOUT if is_team(char.task, JINHSI_TEAM) else FILL_TIMEOUT
    hit = False
    while not char.is_con_full() and char.time_elapsed_accounting_for_freeze(start) < timeout:
        if not hit and char.task.was_hit() is True:
            hit = True
            timeout += HIT_EXTRA_TIME
            char.logger.info(f'hit taken while filling concerto, allow {timeout} s')
        if not char.click_resonance()[0]:
            char.click()
        if liberation:
            char.click_liberation(wait_if_cd_ready=0)
        char.sleep(0.1)
