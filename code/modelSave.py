# IMPORTS
import os
import json
from datetime import datetime

# specifying the file in which the backups will be stored
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saves.json")

def _load_all():
    """Reads the whole save file and returns a dictionary."""
    if not os.path.exists(SAVE_FILE):
        return {}
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            else:
                return {}
    except Exception as e:
        print("Error reading saves: {}".format(e))
        return {}


def _write_all(data):
    """Writes the whole saves dictionary to disk."""
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print("Error writing saves: {}".format(e))
        return False


def save_game(nickname, state):
    """Stores (or overwrites) the current game of a player identified by nickname."""
    if not nickname:
        return False
    data = _load_all()
    profile = data.get(nickname, {})
    state = dict(state)
    state["date"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    profile["current_game"] = state
    data[nickname] = profile
    return _write_all(data)


def load_game(nickname):
    """Returns the saved current game of a player, or None if there is none."""
    if not nickname:
        return None
    profile = _load_all().get(nickname, {})
    return profile.get("current_game")


def has_save(nickname):
    """Tells whether the player has a saved game in progress."""
    return load_game(nickname) is not None


def delete_game(nickname):
    """Deletes the player's current game (e.g. after a win or a game over)."""
    if not nickname:
        return
    data = _load_all()
    profile = data.get(nickname)
    if profile and "current_game" in profile:
        del profile["current_game"]
        data[nickname] = profile
        _write_all(data)


def record_best_time(nickname, identifier, time):
    """Keeps the player's best time (in seconds) for a given grid."""
    if not nickname:
        return
    data = _load_all()
    profile = data.get(nickname, {})
    scores = profile.get("best_times", {})
    key = str(identifier)
    if key not in scores or time < scores[key]:
        scores[key] = time
    profile["best_times"] = scores
    data[nickname] = profile
    _write_all(data)


def get_all_scores():
    """Returns every recorded best time, for the scoreboard."""
    data = _load_all()
    scores = []
    for nickname, profile in data.items():
        best = profile.get("best_times", {})
        for identifier, time in best.items():
            scores.append((nickname, identifier, time))

    def _sort_key(entry):
        _, identifier, time = entry
        try:
            grid = (0, int(identifier))
        except (ValueError, TypeError):
            grid = (1, str(identifier))
        return (grid, time)

    scores.sort(key=_sort_key)
    return scores


def record_game_stats(nickname, won, hints_used, errors):
    """Updates the player's profile after a game ends (win or loss)."""
    if not nickname:
        return
    data = _load_all()
    profile = data.get(nickname, {})
    stats = profile.get("statistics", {
        "games_played": 0,
        "wins": 0,
        "losses": 0,
        "current_win_streak": 0,
        "best_streak": 0,
        "total_hints_used": 0,
        "total_errors": 0
    })

    stats["games_played"] += 1
    stats["total_hints_used"] += hints_used
    stats["total_errors"] += errors

    if won:
        stats["wins"] += 1
        stats["current_win_streak"] += 1
        if stats["current_win_streak"] > stats["best_streak"]:
            stats["best_streak"] = stats["current_win_streak"]
    else:
        stats["losses"] += 1
        stats["current_win_streak"] = 0

    profile["statistics"] = stats
    data[nickname] = profile
    _write_all(data)


def get_stats(nickname):
    """Returns the advanced statistics of a player, or None."""
    if not nickname:
        return None
    profile = _load_all().get(nickname, {})
    return profile.get("statistics", None)
