import tkinter as tk
from tkinter import messagebox


# Function to add button value to entry
def click(value):
    entry.insert(tk.END, value)


# Function to calculate result
def calculate():
    try:
        expression = entry.get()

        if expression == "":
            messagebox.showwarning("Warning", "Please enter a calculation.")
            return

        result = eval(expression)

        entry.delete(0, tk.END)
        entry.insert(0, str(result))

    except:
        messagebox.showerror("Error", "Invalid Expression")
        entry.delete(0, tk.END)


# Function to clear entry
def clear():
    entry.delete(0, tk.END)


# Main Window
root = tk.Tk()
root.title("Simple Calculator")
root.geometry("400x700")
root.resizable(False, False)

# Frame
frame = tk.Frame(root)
frame.pack(pady=20)

# Display
entry = tk.Entry(
    frame,
    width=20,
    font=("Arial", 20),
    justify="right"
)
entry.grid(row=0, column=0, columnspan=4, padx=5, pady=10)

# Row 1
button7 = tk.Button(frame, text="7", width=5, height=2,
                    command=lambda: click("7"))
button7.grid(row=1, column=0, padx=3, pady=3)

button8 = tk.Button(frame, text="8", width=5, height=2,
                    command=lambda: click("8"))
button8.grid(row=1, column=1, padx=3, pady=3)

button9 = tk.Button(frame, text="9", width=5, height=2,
                    command=lambda: click("9"))
button9.grid(row=1, column=2, padx=3, pady=3)

button_divide = tk.Button(frame, text="/", width=5, height=2,
                          command=lambda: click("/"))
button_divide.grid(row=1, column=3, padx=3, pady=3)

# Row 2
button4 = tk.Button(frame, text="4", width=5, height=2,
                    command=lambda: click("4"))
button4.grid(row=2, column=0, padx=3, pady=3)

button5 = tk.Button(frame, text="5", width=5, height=2,
                    command=lambda: click("5"))
button5.grid(row=2, column=1, padx=3, pady=3)

button6 = tk.Button(frame, text="6", width=5, height=2,
                    command=lambda: click("6"))
button6.grid(row=2, column=2, padx=3, pady=3)

button_multiply = tk.Button(frame, text="*", width=5, height=2,
                            command=lambda: click("*"))
button_multiply.grid(row=2, column=3, padx=3, pady=3)

# Row 3
button1 = tk.Button(frame, text="1", width=5, height=2,
                    command=lambda: click("1"))
button1.grid(row=3, column=0, padx=3, pady=3)

button2 = tk.Button(frame, text="2", width=5, height=2,
                    command=lambda: click("2"))
button2.grid(row=3, column=1, padx=3, pady=3)

button3 = tk.Button(frame, text="3", width=5, height=2,
                    command=lambda: click("3"))
button3.grid(row=3, column=2, padx=3, pady=3)

button_minus = tk.Button(frame, text="-", width=5, height=2,
                         command=lambda: click("-"))
button_minus.grid(row=3, column=3, padx=3, pady=3)

# Row 4
button0 = tk.Button(frame, text="0", width=5, height=2,
                    command=lambda: click("0"))
button0.grid(row=4, column=0, padx=3, pady=3)

button_dot = tk.Button(frame, text=".", width=5, height=2,
                       command=lambda: click("."))
button_dot.grid(row=4, column=1, padx=3, pady=3)

button_plus = tk.Button(frame, text="+", width=5, height=2,
                        command=lambda: click("+"))
button_plus.grid(row=4, column=2, padx=3, pady=3)

button_equal = tk.Button(frame, text="=", width=5, height=2,
                         command=calculate)
button_equal.grid(row=4, column=3, padx=3, pady=3)

# Clear Button
clear_button = tk.Button(
    frame,
    text="Clear",
    width=23,
    height=2,
    command=clear
)
clear_button.grid(row=5, column=0, columnspan=4, pady=10)

# Run Program
root.mainloop()