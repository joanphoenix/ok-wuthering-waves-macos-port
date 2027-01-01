"""Fixed order for the Mornye, Denia, Qingxiao team: both supports hand their Outro buff to Qingxiao."""
from src.char.BaseChar import SwitchPriority

ORDER = ('Mornye', 'Denia', 'Qingxiao')
# Longest a support keeps attacking to fill concerto before leaving anyway.
SUPPORT_TIMEOUT = 12


def is_qingxiao_team(task):
    return {type(char).__name__ for char in task.chars if char} == set(ORDER)


def team_priority(char, current_char):
    """Return the switch priority inside this team, or None to use the usual rules."""
    if current_char is None or current_char is char or not is_qingxiao_team(char.task):
        return None
    if any(getattr(teammate, 'is_down', False) is True for teammate in char.task.chars if teammate):
        return None
    next_name = ORDER[(ORDER.index(type(current_char).__name__) + 1) % len(ORDER)]
    return SwitchPriority.NORMAL if type(char).__name__ == next_name else SwitchPriority.NO
