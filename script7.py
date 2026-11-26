import tkinter as tk
from tkinter import ttk, messagebox


def calculate():
    try:
        age = int(age_var.get())
        weight = float(weight_var.get())

        if age <= 0:
            messagebox.showerror("Error", "Please enter a valid age.")
            return

        if weight <= 0:
            messagebox.showerror("Error", "Please enter a valid weight.")
            return

        # Nutrient calculations based on age groups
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