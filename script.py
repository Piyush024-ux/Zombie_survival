import tkinter as tk
import random

num = random.randint(1, 10)

def check():
    guess = int(entry.get())

    if guess == num:
        result.config(text="Correct!")
    elif guess < num:
        result.config(text="Too Low!")
    else:
        result.config(text="Too High!")

root = tk.Tk()
root.geometry("300x200")

tk.Label(root, text="Guess a number (1-10)").pack()

entry = tk.Entry(root)
entry.pack()

tk.Button(root, text="Check", command=check).pack()

result = tk.Label(root, text="")
result.pack()

root.mainloop()  