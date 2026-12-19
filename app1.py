import random
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]


def get_winner(board):
    """Return (winner, winning_line) or (None, None)."""
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    return None, None


def valid_board(board):
    if not isinstance(board, list) or len(board) != 9:
        return False
    if any(cell not in ("", "X", "O") for cell in board):
        return False
    x, o = board.count("X"), board.count("O")
    return abs(x - o) <= 1


def state_of(board):
    winner, line = get_winner(board)
    draw = winner is None and "" not in board
    return {"winner": winner, "line": line, "draw": draw}


def minimax(board, turn, ai, human, depth, alpha, beta):
    winner, _ = get_winner(board)
    if winner == ai:
        return 10 - depth
    if winner == human:
        return depth - 10
    if "" not in board:
        return 0

    if turn == ai:
        best = -100
        for i in range(9):
            if board[i] == "":
                board[i] = ai
                best = max(best, minimax(board, human, ai, human, depth + 1, alpha, beta))
                board[i] = ""
                alpha = max(alpha, best)
                if beta <= alpha:
                    break
        return best
    else:
        best = 100
        for i in range(9):
            if board[i] == "":
                board[i] = human
                best = min(best, minimax(board, ai, ai, human, depth + 1, alpha, beta))
                board[i] = ""
                beta = min(beta, best)
                if beta <= alpha:
                    break
        return best


def best_move(board, ai):
    human = "X" if ai == "O" else "O"
    best_score, moves = -100, []
    for i in range(9):
        if board[i] == "":
            board[i] = ai
            score = minimax(board, human, ai, human, 1, -100, 100)
            board[i] = ""
            if score > best_score:
                best_score, moves = score, [i]
            elif score == best_score:
                moves.append(i)
    return random.choice(moves)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state", methods=["POST"])
def api_state():
    data = request.get_json(silent=True) or {}
    board = data.get("board")
    if not valid_board(board):
        return jsonify(error="Invalid board"), 400
    return jsonify(state_of(board))


@app.route("/api/ai", methods=["POST"])
def api_ai():
    data = request.get_json(silent=True) or {}
    board = data.get("board")
    ai = data.get("ai")
    difficulty = data.get("difficulty", "hard")

    if not valid_board(board) or ai not in ("X", "O"):
        return jsonify(error="Invalid request"), 400
    if get_winner(board)[0] or "" not in board:
        return jsonify(error="Game is already over"), 400

    empty = [i for i, c in enumerate(board) if c == ""]

    if difficulty == "easy":
        move = random.choice(empty)
    elif difficulty == "medium":
        move = random.choice(empty) if random.random() < 0.4 else best_move(board, ai)
    else:
        move = best_move(board, ai)

    board[move] = ai
    return jsonify(move=move, **state_of(board))


if __name__ == "__main__":
    app.run(debug=True)