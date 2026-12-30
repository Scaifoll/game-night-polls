import pytest

from game_readiness_bot.logic import decide_reminder


PARTICIPANTS = frozenset({1, 2, 3, 4})


def test_fixed_checkpoint_mentions_only_unvoted() -> None:
    decision = decide_reminder(PARTICIPANTS, {1: 0}, "15:00")

    assert decision.should_send is True
    assert decision.unvoted_ids == (2, 3, 4)
    assert decision.latest_positive_time == "20:00"


def test_all_voted_skips_reminder() -> None:
    decision = decide_reminder(PARTICIPANTS, {1: 0, 2: 1, 3: 3, 4: 4}, "18:00")

    assert decision.should_send is False
    assert decision.reason == "all_voted"


def test_three_negative_votes_skip_but_do_not_disable_future_checks() -> None:
    at_1500 = decide_reminder(PARTICIPANTS, {1: 3, 2: 4, 3: 5}, "15:00")
    after_revote = decide_reminder(PARTICIPANTS, {1: 2, 2: 4, 3: 5}, "18:00")

    assert at_1500.should_send is False
    assert at_1500.reason == "three_negative_votes"
    assert after_revote.should_send is True
    assert after_revote.unvoted_ids == (4,)


def test_only_latest_positive_pregame_slot_sends() -> None:
    votes = {1: 0, 2: 2}

    assert decide_reminder(PARTICIPANTS, votes, "19:30").should_send is False
    assert decide_reminder(PARTICIPANTS, votes, "20:30").should_send is False
    assert decide_reminder(PARTICIPANTS, votes, "21:30").should_send is True


def test_no_positive_time_skips_pregame_reminders() -> None:
    decision = decide_reminder(PARTICIPANTS, {1: 3}, "19:30")

    assert decision.should_send is False
    assert decision.reason == "no_positive_time"


def test_outsider_vote_is_ignored() -> None:
    decision = decide_reminder(PARTICIPANTS, {99: 2}, "15:00")

    assert decision.should_send is True
    assert decision.unvoted_ids == (1, 2, 3, 4)
    assert decision.latest_positive_time is None


def test_unknown_slot_is_rejected() -> None:
    with pytest.raises(ValueError):
        decide_reminder(PARTICIPANTS, {}, "17:00")
