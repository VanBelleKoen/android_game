import json
from datetime import datetime


_SCORE_FILE = "game_score.jsonl"


def load_highscore():
    highscore = 0

    try:
        with open(_SCORE_FILE, "r") as file_handle:
            for line in file_handle:
                line = line.strip()
                if not line:
                    continue

                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                highscore = max(highscore, int(entry.get("highscore", 0)))
    except FileNotFoundError:
        pass

    return highscore


def save_score(score, highscore):
    entry = {
        "timestamp": datetime.now().isoformat(timespec="milliseconds"),
        "score": score,
        "highscore": highscore,
    }

    with open(_SCORE_FILE, "a") as file_handle:
        file_handle.write(json.dumps(entry) + "\n")