import os
import random

ROWS = 4
COLS = 4
SYMBOLS = "ABCDEFGH"
COLUMN_NAMES = "ABCD"


def create_board():
    cards = list(SYMBOLS) * 2
    random.shuffle(cards)
    return [cards[row * COLS : (row + 1) * COLS] for row in range(ROWS)]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_board(board, revealed):
    print("    " + "   ".join(COLUMN_NAMES))
    for row in range(ROWS):
        cells = []
        for col in range(COLS):
            if (row, col) in revealed:
                cells.append(board[row][col])
            else:
                cells.append("*")
        print(f" {row + 1}  " + "   ".join(cells))
    print()


def parse_coordinate(text):
    text = text.strip().upper()
    if len(text) != 2:
        return None
    col_name, row_name = text[0], text[1]
    if col_name not in COLUMN_NAMES or not row_name.isdigit():
        return None
    row = int(row_name) - 1
    col = COLUMN_NAMES.index(col_name)
    if not (0 <= row < ROWS):
        return None
    return (row, col)


def get_choice(prompt, taken):
    while True:
        text = input(prompt)
        cell = parse_coordinate(text)
        if cell is None:
            print("Please enter a column and row, like A1.")
        elif cell in taken:
            print("That card is already face up. Pick another one.")
        else:
            return cell


def main():
    board = create_board()
    matched = set()
    turns = 0

    while len(matched) < ROWS * COLS:
        clear_screen()
        print("=== Memory Game ===\n")
        print_board(board, matched)

        first = get_choice("Pick the first card (e.g. A1): ", matched)

        clear_screen()
        print("=== Memory Game ===\n")
        print_board(board, matched | {first})

        second = get_choice("Pick the second card: ", matched | {first})
        turns += 1

        clear_screen()
        print("=== Memory Game ===\n")
        print_board(board, matched | {first, second})

        row1, col1 = first
        row2, col2 = second
        if board[row1][col1] == board[row2][col2]:
            matched |= {first, second}
            print("It's a match!")
        else:
            print("Not a match.")
        input("Press Enter to continue...")

    clear_screen()
    print("=== Memory Game ===\n")
    print_board(board, matched)
    print(f"You won! You found all the pairs in {turns} turns.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
