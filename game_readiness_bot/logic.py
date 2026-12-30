from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, AbstractSet


POLL_QUESTION = "Готовы ли вы сегодня поиграть?"
POLL_OPTIONS = (
    "Да, готов с 20:00",
    "Да, готов с 21:00",
    "Да, готов с 22:00",
    "Нет, сегодня не дома",
    "Нет, сегодня работаю",
    "Нет, сегодня нет вайба",
)

POSITIVE_TIMES = {0: "20:00", 1: "21:00", 2: "22:00"}
NEGATIVE_OPTIONS = frozenset({3, 4, 5})
FIXED_SLOTS = frozenset({"15:00", "18:00"})
PREGAME_SLOTS = {"19:30": "20:00", "20:30": "21:00", "21:30": "22:00"}


@dataclass(frozen=True, slots=True)
class ReminderDecision:
    should_send: bool
    unvoted_ids: tuple[int, ...]
    negative_count: int
    latest_positive_time: str | None
    reason: str


def decide_reminder(
    participant_ids: AbstractSet[int],
    votes: Mapping[int, int],
    slot: str,
    *,
    fixed_slots: AbstractSet[str] = FIXED_SLOTS,
    pregame_slots: Mapping[str, str] = PREGAME_SLOTS,
    negative_options: AbstractSet[int] = NEGATIVE_OPTIONS,
    positive_times: Mapping[int, str] = POSITIVE_TIMES,
    negative_threshold: int = 3,
) -> ReminderDecision:
    """Decide from the latest votes whether this checkpoint sends a reminder."""
    tracked_votes = {
        user_id: option_id
        for user_id, option_id in votes.items()
        if user_id in participant_ids
    }
    unvoted = tuple(sorted(participant_ids - tracked_votes.keys()))
    negative_count = sum(option_id in negative_options for option_id in tracked_votes.values())
    positive_times = [
        positive_times[option_id]
        for option_id in tracked_votes.values()
        if option_id in positive_times
    ]
    latest_positive = max(positive_times) if positive_times else None

    common = {
        "unvoted_ids": unvoted,
        "negative_count": negative_count,
        "latest_positive_time": latest_positive,
    }
    if not unvoted:
        return ReminderDecision(False, reason="all_voted", **common)
    if negative_count >= negative_threshold:
        return ReminderDecision(False, reason="three_negative_votes", **common)
    if slot in fixed_slots:
        return ReminderDecision(True, reason="fixed_checkpoint", **common)
    if slot in pregame_slots:
        if latest_positive is None:
            return ReminderDecision(False, reason="no_positive_time", **common)
        if pregame_slots[slot] != latest_positive:
            return ReminderDecision(False, reason="not_latest_positive_time", **common)
        return ReminderDecision(True, reason="current_pregame_checkpoint", **common)
    raise ValueError(f"Неизвестная точка проверки: {slot}")
