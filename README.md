# Game Night Polls

The scheduling logic from a Telegram game-night bot. Decide whom to remind when players change their votes.

[![Checks](https://github.com/Scaifoll/game-night-polls/actions/workflows/check.yml/badge.svg)](https://github.com/Scaifoll/game-night-polls/actions/workflows/check.yml)

## A vote changes the plan

At 19:30, one player is ready for 20:00, another for 22:00 and two have yet to vote. The reminder waits until 21:30, half an hour before the latest positive answer.

```python
from game_readiness_bot.logic import decide_reminder

group = {1, 2, 3, 4}
votes = {1: 0, 2: 2}
assert not decide_reminder(group, votes, "19:30").should_send
decision = decide_reminder(group, votes, "21:30")
assert decision.should_send and decision.unvoted_ids == (3, 4)
```

[The decision function](game_readiness_bot/logic.py) takes the latest vote per participant. It ignores outsiders, skips reminders after three negative votes and stops when everyone has responded. Two fixed afternoon checkpoints use the same guard conditions.

This extract contains the scheduling code and [seven tests](tests/test_logic.py). It runs without a chat, a bot token or a background scheduler.

## Local setup

Use Python 3.12 from the repository root in an activated virtual environment.

```sh
python -m pip install -r requirements.txt
python -m pytest -q
```
