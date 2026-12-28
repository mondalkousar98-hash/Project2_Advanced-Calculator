import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime, timedelta
import calendar
import math
import ast
import operator


# ==============================
# SAFE CALCULATOR
# ==============================

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_calculate(expression):
    if len(expression) > 200:
        raise ValueError("Expression too long")

    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

        if isinstance(node, ast.BinOp):
            operation = OPS.get(type(node.op))
            if operation:
                left = evaluate(node.left)
                right = evaluate(node.right)

                if isinstance(node.op, ast.Pow):
                    if abs(right) > 100 or abs(left) > 1e100:
                        raise ValueError("Power too large")

                return operation(left, right)

        if isinstance(node, ast.UnaryOp):
            operation = OPS.get(type(node.op))
            if operation:
                return operation(evaluate(node.operand))

        raise ValueError("Invalid expression")

    result = evaluate(tree)

    if isinstance(result, complex):
        raise ValueError("Complex results not supported")

    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("Result is not finite")

    return result


# ==============================
# MAIN APPLICATION
# ==============================

class Advanced_Calculator:

    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Calculator")
        self.root.geometry("1020x720")
        self.root.minsize(650, 400)
        self.root.configure(bg="#050134")

        self.history = []
        self.expression = tk.StringVar(value="")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background="#5F1D0A"
        )

        style.configure(
            "TNotebook.Tab",
            padding=[12, 8],
            font=("Arial", 10, "bold")
        )

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.scientific_tab()
        self.age_tab()
        self.loan_tab()

        self.converter_tab(
            "Length",
            {
                "Meter": 1,
                "Kilometer": 1000,
                "Centimeter": 0.01,
                "Millimeter": 0.001,
                "Mile": 1609.344,
                "Yard": 0.9144,
                "Foot": 0.3048,
                "Inch": 0.0254
            }
        )

        self.converter_tab(
            "Area",
            {
                "Square Meter": 1,
                "Square Kilometer": 1_000_000,
                "Square Centimeter": 0.0001,
                "Square Foot": 0.09290304,
                "Square Yard": 0.83612736,
                "Acre": 4046.8564224,
                "Hectare": 10000
            }
        )

        self.converter_tab(
            "Speed",
            {
                "m/s": 1,
                "km/h": 1 / 3.6,
                "mph": 0.44704,
                "Knot": 0.514444444
            }
        )

        self.converter_tab(
            "Time",
            {
                "Second": 1,
                "Minute": 60,
                "Hour": 3600,
                "Day": 86400,
                "Week": 604800
            }
        )

        self.converter_tab(
            "Weight",
            {
                "Kilogram": 1,
                "Gram": 0.001,
                "Milligram": 0.000001,
                "Pound": 0.45359237,
                "Ounce": 0.028349523125,
                "Tonne": 1000
            }
        )

        self.temperature_tab()
        self.bmi_tab()
        self.speed_distance_time_tab()
        self.history_tab()

    # ==============================
    # COMMON UI FUNCTIONS
    # ==============================

    def new_tab(self, title):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=title)
        return frame

    def label(self, parent, text):
        return ttk.Label(
            parent,
            text=text,
            font=("Arial", 12)
        )

    def entry(self, parent):
        widget = ttk.Entry(
            parent,
            font=("Arial", 12),
            width=25
        )
        return widget

    def button(self, parent, text, command):
        return ttk.Button(
            parent,
            text=text,
            command=command
        )

    def show_error(self, error):
        messagebox.showerror(
            "Error",
            str(error)
        )

    def add_history(self, text):
        self.history.append(text)

        if hasattr(self, "history_box"):
            self.history_box.insert("end", text)
            self.history_box.yview_moveto(1)

    # ==============================
    # SCIENTIFIC CALCULATOR
    # ==============================

    def scientific_tab(self):
        tab = self.new_tab("Scientific")

        display = ttk.Entry(
            tab,
            textvariable=self.expression,
            font=("Arial", 24),
            justify="right"
        )
        display.pack(
            fill="x",
            padx=20,
            pady=20,
            ipady=12
        )

        frame = ttk.Frame(tab)
        frame.pack(
            expand=True,
            fill="both",
            padx=20,
            pady=10
        )

        buttons = [
            ["C", "DEL", "(", ")", "/"],
            ["sin", "cos", "tan", "sqrt", "*"],
            ["log", "ln", "x²", "xʸ", "-"],
            ["7", "8", "9", "!", "+"],
            ["4", "5", "6", "%", "π"],
            ["1", "2", "3", ".", "e"],
            ["0", "00", "=", "Ans", "±"]
        ]

        def click(value):
            current = self.expression.get()

            try:
                if value == "C":
                    self.expression.set("")
                    return

                if value == "DEL":
                    self.expression.set(current[:-1])
                    return

                if value == "=":
                    result = safe_calculate(current)
                    self.add_history(f"{current} = {result}")
                    self.expression.set(str(result))
                    return

                if value == "Ans":
                    if self.history:
                        # The last scientific result is tracked
                        self.expression.set(
                            str(getattr(self, "last_answer", 0))
                        )
                    return

                if value == "±":
                    if current:
                        result = -safe_calculate(current)
                        self.expression.set(str(result))
                    return

                if value in [
                    "sin", "cos", "tan",
                    "sqrt", "log", "ln", "!"
                ]:
                    number = safe_calculate(current)

                    if value == "sin":
                        result = math.sin(math.radians(number))
                    elif value == "cos":
                        result = math.cos(math.radians(number))
                    elif value == "tan":
                        if abs(math.cos(math.radians(number))) < 1e-12:
                            raise ValueError("Tangent undefined")
                        result = math.tan(math.radians(number))
                    elif value == "sqrt":
                        result = math.sqrt(number)
                    elif value == "log":
                        result = math.log10(number)
                    elif value == "ln":
                        result = math.log(number)
                    else:
                        if number < 0 or int(number) != number:
                            raise ValueError(
                                "Factorial needs a non-negative integer"
                            )
                        if number > 1000:
                            raise ValueError("Factorial too large")
                        result = math.factorial(int(number))

                    if isinstance(result, float):
                        result = round(result, 10)

                    self.last_answer = result
                    self.add_history(
                        f"{value}({number}) = {result}"
                    )
                    self.expression.set(str(result))
                    return

                replacements = {
                    "x²": "**2",
                    "xʸ": "**",
                    "π": str(math.pi),
                    "e": str(math.e),
                    "%": "/100"
                }

                self.expression.set(
                    current + replacements.get(value, value)
                )

            except Exception as error:
                self.show_error(error)

        for row_index, row in enumerate(buttons):
            frame.rowconfigure(row_index, weight=1)

            for col_index, value in enumerate(row):
                ttk.Button(
                    frame,
                    text=value,
                    command=lambda v=value: click(v)
                ).grid(
                    row=row_index,
                    column=col_index,
                    sticky="nsew",
                    padx=3,
                    pady=3
                )

        for column in range(5):
            frame.columnconfigure(column, weight=1)

        # Track normal calculation results
        original_add_history = self.add_history

        def tracked_history(text):
            original_add_history(text)
            if " = " in text:
                try:
                    self.last_answer = float(text.rsplit(" = ", 1)[1])
                except (ValueError, OverflowError):
                    pass

        self.add_history = tracked_history

    # ==============================
    # AGE CALCULATOR
    # ==============================

    def age_tab(self):
        tab = self.new_tab("Age Calculator")

        self.label(
            tab,
            "Enter Date of Birth (DD-MM-YYYY)"
        ).pack(pady=15)

        dob_entry = self.entry(tab)
        dob_entry.pack(pady=5)

        result_label = self.label(tab, "")

        def calculate_age():
            try:
                dob = datetime.strptime(
                    dob_entry.get(),
                    "%d-%m-%Y"
                ).date()

                today = date.today()

                if dob > today:
                    raise ValueError(
                        "Date of birth cannot be in the future"
                    )

                years = today.year - dob.year
                months = today.month - dob.month
                days = today.day - dob.day

                if days < 0:
                    months -= 1
                    previous_month = today.month - 1 or 12
                    previous_year = (
                        today.year if today.month > 1
                        else today.year - 1
                    )
                    days += calendar.monthrange(
                        previous_year,
                        previous_month
                    )[1]

                if months < 0:
                    years -= 1
                    months += 12

                total_days = (today - dob).days

                result = (
                    f"Age: {years} years, "
                    f"{months} months, {days} days\n"
                    f"Total Days Lived: {total_days:,}"
                )

                result_label.config(text=result)
                self.add_history(result.replace("\n", " | "))

            except Exception as error:
                self.show_error(error)

        self.button(
            tab,
            "Calculate Age",
            calculate_age
        ).pack(pady=15)

        result_label.pack(pady=10)

    # ==============================
    # LOAN / EMI CALCULATOR
    # ==============================

    def loan_tab(self):
        tab = self.new_tab("Loan / EMI")

        self.label(
            tab,
            "Loan Amount"
        ).pack(pady=8)

        amount_entry = self.entry(tab)
        amount_entry.pack()

        self.label(
            tab,
            "Annual Interest Rate (%)"
        ).pack(pady=8)

        rate_entry = self.entry(tab)
        rate_entry.pack()

        self.label(
            tab,
            "Loan Duration (Years)"
        ).pack(pady=8)

        years_entry = self.entry(tab)
        years_entry.pack()

        result_label = self.label(tab, "")

        def calculate_emi():
            try:
                principal = float(amount_entry.get())
                annual_rate = float(rate_entry.get())
                years = float(years_entry.get())

                if not all(
                    math.isfinite(x)
                    for x in (principal, annual_rate, years)
                ):
                    raise ValueError("Enter finite numbers")

                if principal <= 0 or years <= 0:
                    raise ValueError(
                        "Amount and duration must be positive"
                    )

                if annual_rate < 0:
                    raise ValueError(
                        "Interest rate cannot be negative"
                    )

                months = round(years * 12)

                if months < 1:
                    raise ValueError(
                        "Duration must be at least one month"
                    )

                monthly_rate = annual_rate / 1200

                if monthly_rate == 0:
                    emi = principal / months
                else:
                    factor = (1 + monthly_rate) ** months
                    emi = (
                        principal * monthly_rate * factor
                        / (factor - 1)
                    )

                total_payment = emi * months
                total_interest = total_payment - principal

                result = (
                    f"Monthly EMI: {emi:,.2f}\n"
                    f"Total Interest: {total_interest:,.2f}\n"
                    f"Total Payment: {total_payment:,.2f}"
                )

                result_label.config(text=result)
                self.add_history(
                    f"Loan {principal}: EMI {emi:.2f}"
                )

            except Exception as error:
                self.show_error(error)

        self.button(
            tab,
            "Calculate EMI",
            calculate_emi
        ).pack(pady=20)

        result_label.pack(pady=10)

    # ==============================
    # UNIVERSAL UNIT CONVERTER
    # ==============================

    def converter_tab(self, title, units):
        tab = self.new_tab(title)

        self.label(
            tab,
            f"{title} Converter"
        ).pack(pady=15)

        value_entry = self.entry(tab)
        value_entry.pack(pady=8)

        unit_names = list(units.keys())

        from_unit = ttk.Combobox(
            tab,
            values=unit_names,
            state="readonly"
        )
        from_unit.current(0)
        from_unit.pack(pady=8)

        self.label(tab, "Convert To").pack(pady=5)

        to_unit = ttk.Combobox(
            tab,
            values=unit_names,
            state="readonly"
        )
        to_unit.current(1)
        to_unit.pack(pady=8)

        result_label = self.label(tab, "")

        def convert():
            try:
                value = float(value_entry.get())

                if not math.isfinite(value):
                    raise ValueError("Enter a finite number")

                base_value = value * units[from_unit.get()]
                result = base_value / units[to_unit.get()]

                if not math.isfinite(result):
                    raise ValueError("Result is too large")

                text = (
                    f"{value:g} {from_unit.get()} = "
                    f"{result:.10g} {to_unit.get()}"
                )

                result_label.config(text=text)
                self.add_history(text)

            except Exception as error:
                self.show_error(error)

        self.button(
            tab,
            "Convert",
            convert
        ).pack(pady=20)

        result_label.pack(pady=10)

    # ==============================
    # TEMPERATURE CONVERTER
    # ==============================

    def temperature_tab(self):
        tab = self.new_tab("Temperature")

        self.label(
            tab,
            "Temperature Converter"
        ).pack(pady=15)

        value_entry = self.entry(tab)
        value_entry.pack(pady=8)

        units = ["Celsius", "Fahrenheit", "Kelvin"]

        from_unit = ttk.Combobox(
            tab,
            values=units,
            state="readonly"
        )
        from_unit.current(0)
        from_unit.pack(pady=8)

        to_unit = ttk.Combobox(
            tab,
            values=units,
            state="readonly"
        )
        to_unit.current(1)
        to_unit.pack(pady=8)

        result_label = self.label(tab, "")

        def convert():
            try:
                value = float(value_entry.get())
                if not math.isfinite(value):
                    raise ValueError("Enter a finite number")

                source = from_unit.get()
                target = to_unit.get()

                if source == "Celsius":
                    celsius = value
                elif source == "Fahrenheit":
                    celsius = (value - 32) * 5 / 9
                else:
                    celsius = value - 273.15

                if celsius < -273.15 - 1e-9:
                    raise ValueError(
                        "Temperature below absolute zero"
                    )

                if target == "Celsius":
                    result = celsius
                elif target == "Fahrenheit":
                    result = celsius * 9 / 5 + 32
                else:
                    result = celsius + 273.15

                text = (
                    f"{value:g} {source} = "
                    f"{result:.6g} {target}"
                )

                result_label.config(text=text)
                self.add_history(text)

            except Exception as error:
                self.show_error(error)

        self.button(
            tab,
            "Convert Temperature",
            convert
        ).pack(pady=20)

        result_label.pack(pady=10)

    # ==============================
    # BMI CALCULATOR
    # ==============================

    def bmi_tab(self):
        tab = self.new_tab("BMI")

        self.label(
            tab,
            "Weight (kg)"
        ).pack(pady=10)

        weight_entry = self.entry(tab)
        weight_entry.pack()

        self.label(
            tab,
            "Height (cm)"
        ).pack(pady=10)

        height_entry = self.entry(tab)
        height_entry.pack()

        result_label = self.label(tab, "")

        def calculate_bmi():
            try:
                weight = float(weight_entry.get())
                height = float(height_entry.get()) / 100

                if not math.isfinite(weight) or not math.isfinite(height):
                    raise ValueError("Enter finite numbers")

                if weight <= 0 or height <= 0:
                    raise ValueError(
                        "Weight and height must be positive"
                    )

                bmi = weight / (height ** 2)

                if bmi < 18.5:
                    category = "Underweight"
                elif bmi < 25:
                    category = "Normal"
                elif bmi < 30:
                    category = "Overweight"
                else:
                    category = "Obese"

                text = (
                    f"BMI: {bmi:.2f}\n"
                    f"Category: {category}"
                )

                result_label.config(text=text)
                self.add_history(
                    f"BMI: {bmi:.2f} ({category})"
                )

            except Exception as error:
                self.show_error(error)

        self.button(
            tab,
            "Calculate BMI",
            calculate_bmi
        ).pack(pady=20)

        result_label.pack(pady=10)

    # ==============================
    # SPEED / DISTANCE / TIME
    # ==============================

    def speed_distance_time_tab(self):
        tab = self.new_tab("Distance-Time")

        self.label(
            tab,
            "Speed / Distance / Time Calculator"
        ).pack(pady=15)

        self.label(
            tab,
            "Speed (km/h)"
        ).pack(pady=5)

        speed_entry = self.entry(tab)
        speed_entry.pack()

        self.label(
            tab,
            "Distance (km)"
        ).pack(pady=5)

        distance_entry = self.entry(tab)
        distance_entry.pack()

        self.label(
            tab,
            "Time (hours)"
        ).pack(pady=5)

        time_entry = self.entry(tab)
        time_entry.pack()

        result_label = self.label(tab, "")

        def calculate():
            try:
                values = [
                    speed_entry.get().strip(),
                    distance_entry.get().strip(),
                    time_entry.get().strip()
                ]

                if values.count("") != 1:
                    raise ValueError(
                        "Leave exactly one field empty"
                    )

                speed, distance, time = [
                    float(v) if v else None
                    for v in values
                ]

                for number in (speed, distance, time):
                    if number is not None:
                        if not math.isfinite(number) or number < 0:
                            raise ValueError(
                                "Enter finite, non-negative values"
                            )

                if speed is None:
                    if time == 0:
                        raise ValueError("Time cannot be zero")
                    result = distance / time
                    text = f"Speed = {result:.4f} km/h"

                elif distance is None:
                    result = speed * time
                    text = f"Distance = {result:.4f} km"

                else:
                    if speed == 0:
                        raise ValueError("Speed cannot be zero")
                    result = distance / speed
                    text = f"Time = {result:.4f} hours"

                result_label.config(text=text)
                self.add_history(text)

            except Exception as error:
                self.show_error(error)

        self.button(
            tab,
            "Calculate",
            calculate
        ).pack(pady=20)

        result_label.pack(pady=10)

    # ==============================
    # HISTORY
    # ==============================

    def history_tab(self):
        tab = self.new_tab("History")

        self.history_box = tk.Listbox(
            tab,
            font=("Arial", 11),
            bg="#1f2937",
            fg="white",
            selectbackground="#2563eb"
        )

        self.history_box.pack(
            expand=True,
            fill="both",
            padx=15,
            pady=15
        )

        def clear_history():
            self.history.clear()
            self.history_box.delete(0, "end")

        self.button(
            tab,
            "Clear History",
            clear_history
        ).pack(pady=10)


# ==============================
# START APPLICATION
# ==============================

if __name__ == "__main__":
    root = tk.Tk()
    app = Advanced_Calculator(root)
    root.mainloop()