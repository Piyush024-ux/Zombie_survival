from tkinter import *

def add():
    c = int(a.get()) + int(b.get())
    l.config(text="Sum = " + str(c))

root = Tk()

a = Entry(root)
a.pack()

b = Entry(root)
b.pack()

Button(root, text="Add", command=add).pack()

l = Label(root, text="")
l.pack()


root.mainloop()