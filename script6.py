import tkinter as tk
from tkinter import ttk, messagebox


def calculate():

    age_text = age_var.get().strip()
    weight_text = weight_var.get().strip()

    # Check for empty inputs
    if not age_text or not weight_text:
        messagebox.showwarning(
            "Missing Input",
            "Please enter both Age and Weight."
        )
        result_label.config(text="Enter age and weight.")
        return

    try:
        age = int(age_text)
        weight = float(weight_text)

        # Validation
        if age <= 0:
            messagebox.showerror(
                "Invalid Age",
                "Age must be greater than 0."
            )
            return

        if weight <= 0:
            messagebox.showerror(
                "Invalid Weight",
                "Weight must be greater than 0."
            )
            return

        # Nutrient calculations
        if age <= 3:
            calories = weight * 100
            protein = weight * 1.2
            water = weight * 100
            fruits = "2-3 servings"
            grains = "3 servings"
            dairy = "2 servings"

        elif age <= 8:
            calories = weight * 80
            protein = weight * 1.0
            water = weight * 80
            fruits = "3-4 servings"
            grains = "4-5 servings"
            dairy = "2-3 servings"

        elif age <= 13:
            calories = weight * 70
            protein = weight * 1.0
            water = weight * 60
            fruits = "4-5 servings"
            grains = "5-6 servings"
            dairy = "3 servings"

        else:
            calories = weight * 60
            protein = weight * 0.9
            water = weight * 50
            fruits = "5 servings"
            grains = "6 servings"
            dairy = "3 servings"

        result = f"""
Daily Nutrient Estimate

Calories : {calories:.0f} kcal
Protein  : {protein:.1f} g
Water    : {water:.0f} ml

Fruits & Vegetables : {fruits}
Whole Grains        : {grains}
Dairy Products      : {dairy}
"""

        result_label.config(text=result)

    except ValueError:
        messagebox.showerror(
            "Input Error",
            "Please enter valid numbers only."
        )
        result_label.config(text="Enter valid numeric values.")


# Main Window
root = tk.Tk()
root.title("Child Nutrient Calculator")
root.geometry("600x600")


# Heading
title = tk.Label(
    root,
    text="Child Nutrient Calculator",
    font=("Arial", 22, "bold")
)
title.pack(pady=20)


# Input Frame
frame = ttk.Frame(root)
frame.pack(pady=10)


# Age Label
age_label = tk.Label(
    frame,
    text="Age (years):",
    font=("Arial", 12, "bold")
)
age_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

age_var = tk.StringVar()

age_entry = ttk.Entry(
    frame,
    textvariable=age_var,
    width=25
)
age_entry.grid(row=0, column=1, padx=10, pady=10)


# Weight Label
weight_label = tk.Label(
    frame,
    text="Weight (kg):",
    font=("Arial", 12, "bold")
)
weight_label.grid(row=1, column=0, padx=10, pady=10, sticky="w")

weight_var = tk.StringVar()

weight_entry = ttk.Entry(
    frame,
    textvariable=weight_var,
    width=25
)
weight_entry.grid(row=1, column=1, padx=10, pady=10)


# Calculate Button
calculate_button = ttk.Button(
    root,
    text="Calculate Nutrients",
    command=calculate
)
calculate_button.pack(pady=20)


# Result Label
result_label = tk.Label(
    root,
    text="Enter age and weight.",
    font=("Arial", 13),
    justify="left",
    anchor="w",
    relief="groove",
    bd=2,
    padx=15,
    pady=15,
    width=45,
    height=12
)
result_label.pack(pady=20)


root.mainloop()