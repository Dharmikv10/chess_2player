# ♟ Chess — 2 Player Game

A fully-featured 2-player chess game built with **Python** and **Pygame**, featuring a clean dark-themed GUI, move highlighting, check detection, castling, en passant, and pawn promotion.

---

## 📸 Features

- ✅ Complete chess rules (castling, en passant, pawn promotion)
- ✅ Legal move highlighting with green dots
- ✅ Check & checkmate detection
- ✅ King highlighted in red when in check
- ✅ Last move highlighted in yellow
- ✅ Captured pieces panel
- ✅ Move history sidebar
- ✅ Board flip (play from either side)
- ✅ Pawn promotion dialog (Queen, Rook, Bishop, Knight)
- ✅ New Game button
- ✅ Dark elegant GUI theme with Unicode chess symbols

---

## 🗂 Project Structure

```
chess_game/
├── main.py           # GUI, rendering, input handling
├── chess_logic.py    # Board state, move generation, rules engine
├── requirements.txt  # Python dependencies
├── .gitignore        # Git ignore file
└── README.md         # This file
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/chess-game.git
cd chess-game

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate       # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the game
python main.py
```

---

## 🎮 Controls

| Action              | Input                        |
|---------------------|------------------------------|
| Select piece        | Left click on piece          |
| Move piece          | Left click on highlighted square |
| Flip board          | `F` key or Flip Board button |
| New Game            | `N` key or New Game button   |
| Quit                | `Q` / `Esc` or Quit button   |

---

## 🏗 Architecture

### `chess_logic.py`
- **`Piece`** — Represents a chess piece (color, type, moved status)
- **`ChessBoard`** — Full game state:
  - `get_raw_moves()` — All candidate moves for a piece
  - `get_legal_moves()` — Filters out moves leaving king in check
  - `make_move()` — Executes a move, updates state
  - `is_in_check()` — Check detection
  - `promote_pawn()` — Handles promotion

### `main.py`
- **`ChessGame`** — Pygame game loop, rendering, and input:
  - Board drawn with coordinate labels
  - Left panel: captured pieces
  - Right panel: move history + control buttons
  - Overlays: check highlight, last-move highlight, selection

---

## 📤 Pushing to GitHub

```bash
# Initialize git (if not already)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: 2-player chess game with Pygame"

# Add remote (replace with your repo URL)
git remote add origin https://github.com/YOUR_USERNAME/chess-game.git

# Push
git push -u origin main
```

---

## 🛠 Possible Enhancements

- [ ] AI opponent (Minimax + Alpha-Beta pruning)
- [ ] Game timer / clock
- [ ] Save & load games (PGN format)
- [ ] Sound effects
- [ ] Online multiplayer

---

## 📄 License

MIT License — free to use and modify.