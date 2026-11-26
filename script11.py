import tkinter as tk

window = tk.Tk()
window.title("Key Press Example")
window.geometry("400x300")

output = tk.Label(window, text="", font=("Arial", 20))
output.pack(pady=100)

def key_pressed(event):
    if event.keysym == "a":
        output.config(text="Hello")

window.bind("<KeyPress>", key_pressed)

window.mainloop()