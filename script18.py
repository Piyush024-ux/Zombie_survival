import tkinter as tk
from tkinter import messagebox

# Create window
root = tk.Tk()
root.title("Tic-Tac-Toe")
root.geometry("400x480")
root.resizable(False, False)

# Game variables
current_player = "X"
board = [""] * 9
buttons = []


def check_winner():
    winning_combinations = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6)
    ]

    for a, b, c in winning_combinations:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]

    if "" not in board:
        return "Draw"

    return None


def make_move(index):
    global current_player

    if board[index] != "":
        return

    board[index] = current_player
    buttons[index]["text"] = current_player

    result = check_winner()

    if result:
        if result == "Draw":
            messagebox.showinfo("Game Over", "It's a Draw!")
        else:
            messagebox.showinfo("Game Over",
                                f"Player {result} wins!")

        reset_game()
        return

    # Change player
    current_player = "O" if current_player == "X" else "X"

    status_label.config(
        text=f"Player {current_player}'s Turn"
    )


def reset_game():
    global board, current_player

    board = [""] * 9
    current_player = "X"

    for button in buttons:
        button.config(text="")

    status_label.config(text="Player X's Turn")


# Title
title_label = tk.Label(
    root,
    text="Tic-Tac-Toe",
    font=("Arial", 24, "bold")
)
title_label.pack(pady=15)

# Status
status_label = tk.Label(
    root,
    text="Player X's Turn",
    font=("Arial", 14)
)
status_label.pack(pady=5)

# Game board
game_frame = tk.Frame(root)
game_frame.pack(pady=20)

for i in range(9):
    button = tk.Button(
        game_frame,
        text="",
        font=("Arial", 28, "bold"),
        width=5,
        height=2,
        command=lambda i=i: make_move(i)
    )

    button.grid(
        row=i // 3,
        column=i % 3,
        padx=3,
        pady=3
    )

    buttons.append(button)


# Reset button
reset_button = tk.Button(
    root,
    text="Restart Game",
    font=("Arial", 14),
    command=reset_game
)

reset_button.pack(pady=10)

root.mainloop()
