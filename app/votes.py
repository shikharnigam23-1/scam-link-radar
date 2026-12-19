# The class game's shared file: every phone writes its answers here, the projector reads it.
# Results last for the session only (decided Dec 19: nickname leaderboard, no permanent storage).
import fcntl
import json
import time
from contextlib import contextmanager
from pathlib import Path

VOTES = Path(__file__).resolve().parent / "votes.json"
EMPTY = {"round": 0, "class_on": False, "answers": [], "players": []}


@contextmanager
def _locked():
    """Open votes.json with an exclusive lock, so two phones never write at the same moment."""
    VOTES.touch(exist_ok=True)
    with open(VOTES, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            raw = f.read().strip()
            state = json.loads(raw) if raw else json.loads(json.dumps(EMPTY))
            for k, v in EMPTY.items():
                state.setdefault(k, v if not isinstance(v, list) else [])
            yield state
            f.seek(0)
            f.truncate()
            json.dump(state, f)
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def read():
    """The whole shared state (round number, class mode on/off, answers, players)."""
    if not VOTES.exists():
        return json.loads(json.dumps(EMPTY))
    try:
        s = json.loads(VOTES.read_text() or "{}")
    except json.JSONDecodeError:
        s = {}
    return {**json.loads(json.dumps(EMPTY)), **s}


def join(nick):
    """Register a nickname. If it is taken, add a number (Riya, Riya 2, ...). Returns the final name."""
    nick = " ".join(str(nick).split())[:16] or "Player"
    with _locked() as s:
        name, i = nick, 2
        while name in s["players"]:
            name, i = f"{nick[:13]} {i}", i + 1
        s["players"].append(name)
    return name


def add_answer(nick, card, vote, ok, points, mode):
    """Save one answer. A player can answer each card once per mode."""
    with _locked() as s:
        if any(a["nick"] == nick and a["card"] == card and a["mode"] == mode for a in s["answers"]):
            return
        s["answers"].append({"nick": nick, "card": card, "vote": vote, "ok": bool(ok),
                             "points": int(points), "mode": mode, "t": round(time.time(), 1)})


def set_round(n=None, class_on=None):
    """Presenter control: move everyone to round n, and/or switch class mode on or off."""
    with _locked() as s:
        if n is not None:
            s["round"] = max(0, int(n))
        if class_on is not None:
            s["class_on"] = bool(class_on)


def reset():
    """Presenter control: clear all answers and players for a fresh class."""
    with _locked() as s:
        s.update(json.loads(json.dumps(EMPTY)))


def leaderboard(top=10):
    """Top players by total points: [(nick, points, right answers, answered)]."""
    tot = {}
    for a in read()["answers"]:
        p = tot.setdefault(a["nick"], [0, 0, 0])
        p[0] += a["points"]
        p[1] += a["ok"]
        p[2] += 1
    rows = sorted(((n, *v) for n, v in tot.items()), key=lambda r: (-r[1], -r[2]))
    return rows[:top]


def split(card):
    """How the class voted on one card: (said fake, said real)."""
    ans = [a for a in read()["answers"] if a["card"] == card]
    fake = sum(a["vote"] == "scam" for a in ans)
    return fake, len(ans) - fake


def class_accuracy():
    """Share of all answers that were right, or None before anyone answers."""
    ans = read()["answers"]
    return sum(a["ok"] for a in ans) / len(ans) if ans else None
