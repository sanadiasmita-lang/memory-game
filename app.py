import random
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

EMOJIS = ["🐶", "🐱", "🦊", "🐼", "🦁", "🐸", "🐵", "🦄", "🐙", "🦋",
          "🐢", "🐧", "🦉", "🐝", "🐳", "🦒", "🌸", "🍉"]

# level -> number of pairs
LEVELS = {"easy": 6, "medium": 8, "hard": 12}

# Best scores are kept in memory (reset when the server restarts)
best_scores = {level: None for level in LEVELS}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new/<level>")
def new_game(level):
    pairs = LEVELS.get(level, LEVELS["easy"])
    level = level if level in LEVELS else "easy"
    symbols = random.sample(EMOJIS, pairs)
    cards = symbols * 2
    random.shuffle(cards)
    return jsonify(cards=cards, best=best_scores[level])


@app.route("/api/score", methods=["POST"])
def save_score():
    data = request.get_json(silent=True) or {}
    level = data.get("level")
    try:
        moves = int(data.get("moves"))
        seconds = int(data.get("seconds"))
    except (TypeError, ValueError):
        return jsonify(error="Invalid score"), 400

    if level not in LEVELS or moves < LEVELS[level] or seconds < 0:
        return jsonify(error="Invalid score"), 400

    current = best_scores[level]
    is_best = (
        current is None
        or moves < current["moves"]
        or (moves == current["moves"] and seconds < current["seconds"])
    )
    if is_best:
        best_scores[level] = {"moves": moves, "seconds": seconds}

    return jsonify(is_best=is_best, best=best_scores[level])


if __name__ == "__main__":
    app.run(debug=True)