"""Tic-tac-toe played through GitHub issues. Visitors are X, the bot is O."""
import json, os, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README, STATE = ROOT / "README.md", ROOT / "game" / "state.json"
REPO = "https://github.com/hasana3n/hasana3n"
START, END = "<!-- TTT:START -->", "<!-- TTT:END -->"
LINES = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def winner(b):
    return next((b[x] for x, y, z in LINES if b[x] and b[x] == b[y] == b[z]), None)

def finishing(b, mark):
    for i in range(9):
        if not b[i] and winner(b[:i] + [mark] + b[i+1:]):
            return i
    return None

def bot_move(b):
    free = [i for i in range(9) if not b[i]]
    win = finishing(b, "O")
    if win is not None:
        return win
    block = finishing(b, "X")
    if block is not None and random.random() < 0.75:
        return block
    return 4 if 4 in free and random.random() < 0.6 else random.choice(free)

def render(s):
    def cell(i):
        v = s["board"][i]
        if v:
            return {"X": "❌", "O": "⭕"}[v]
        return f"[⬜]({REPO}/issues/new?title=ttt%7Cmove%7C{i}&body=Just+press+Create.)"
    rows = "\n".join("| " + " | ".join(cell(r*3+c) for c in range(3)) + " |" for r in range(3))
    return (f"{s['last']}\n\n|   |   |   |\n|:-:|:-:|:-:|\n{rows}\n\n"
            f"**Visitors:** {s['wins']} · **Bot:** {s['losses']} · **Draws:** {s['draws']}")

def play(s, title):
    m = re.fullmatch(r"ttt\|move\|([0-8])", title.strip())
    if not m:
        return "That is not a move. Click an empty square on the profile."
    i, b = int(m.group(1)), s["board"]
    if b[i]:
        return "That square is already taken. Refresh the profile and pick another one."
    b[i] = "X"
    if winner(b):
        key, text = "wins", "You won! 🎉"
    elif all(b):
        key, text = "draws", "It's a draw."
    else:
        b[bot_move(b)] = "O"
        if winner(b):
            key, text = "losses", "The bot won this one. 🤖"
        elif all(b):
            key, text = "draws", "It's a draw."
        else:
            s["last"] = "Your turn. Click an empty square."
            return "Move played. The bot answered. Go back to the profile for your next turn."
    s[key] += 1
    s["board"] = [""] * 9
    s["last"] = f"Last game: {text} Click any square to start a new one."
    return f"{text} The board is reset for a new game."

def main():
    s = json.loads(STATE.read_text())
    reply = play(s, os.environ.get("TITLE", ""))
    STATE.write_text(json.dumps(s) + "\n")
    page = README.read_text()
    head, rest = page.split(START, 1)
    tail = rest.split(END, 1)[1]
    README.write_text(f"{head}{START}\n{render(s)}\n{END}{tail}")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(reply + "\n")
    else:
        print(reply)

if __name__ == "__main__":
    main()
