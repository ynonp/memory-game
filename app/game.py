import random

ROWS = 4
COLS = 4
SYMBOLS = "ABCDEFGH"


def _new_board():
    cards = list(SYMBOLS) * 2
    random.shuffle(cards)
    return [cards[row * COLS : (row + 1) * COLS] for row in range(ROWS)]


class Game:
    def __init__(self):
        self.board = _new_board()
        self.matched = set()
        self.pending = None  # (row, col) of the first card flipped this turn
        self.turns = 0

    @property
    def won(self):
        return len(self.matched) == ROWS * COLS

    def flip(self, row, col):
        if not (0 <= row < ROWS and 0 <= col < COLS):
            raise ValueError("Cell out of range")
        cell = (row, col)
        if cell in self.matched:
            raise ValueError("Card already matched")
        if cell == self.pending:
            raise ValueError("Card already face up")

        symbol = self.board[row][col]

        if self.pending is None:
            self.pending = cell
            return {
                "status": "first",
                "row": row,
                "col": col,
                "symbol": symbol,
                "turns": self.turns,
                "won": False,
            }

        first_row, first_col = self.pending
        first_symbol = self.board[first_row][first_col]
        self.turns += 1
        self.pending = None

        if first_symbol == symbol:
            self.matched |= {(first_row, first_col), cell}
            return {
                "status": "match",
                "row": row,
                "col": col,
                "symbol": symbol,
                "first": {"row": first_row, "col": first_col, "symbol": first_symbol},
                "won": self.won,
                "turns": self.turns,
            }

        return {
            "status": "no-match",
            "row": row,
            "col": col,
            "symbol": symbol,
            "first": {"row": first_row, "col": first_col, "symbol": first_symbol},
            "turns": self.turns,
            "won": False,
        }

    def state(self):
        matched = [
            {"row": row, "col": col, "symbol": self.board[row][col]}
            for row, col in sorted(self.matched)
        ]
        return {
            "rows": ROWS,
            "cols": COLS,
            "matched": matched,
            "pending": (
                {"row": self.pending[0], "col": self.pending[1]}
                if self.pending
                else None
            ),
            "turns": self.turns,
            "won": self.won,
        }


games: dict[str, Game] = {}


def get_or_create_game(session_id: str) -> Game:
    game = games.get(session_id)
    if game is None:
        game = Game()
        games[session_id] = game
    return game


def new_game(session_id: str) -> Game:
    game = Game()
    games[session_id] = game
    return game
