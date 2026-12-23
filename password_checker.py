"""Password Strength Checker (VirtualWorks Task 1).

python password_checker.py          graphical window
python password_checker.py --cli    terminal, hidden input with getpass
python password_checker.py --test   run test_passwords.csv

Passwords are never printed, logged or saved.
"""
import csv
import re
import sys
import warnings
from getpass import GetPassWarning, getpass
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
COLORS = {"Weak": "#c62828", "Medium": "#e67e00", "Strong": "#2e7d32"}
SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789",
             "qwertyuiop", "asdfghjkl", "zxcvbnm")


def load_common(path=FOLDER / "common_passwords.txt"):
    """Return the common passwords in lower case."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    words = {s.strip().lower() for s in lines if s.strip() and not s.startswith("#")}
    if not words:
        raise ValueError("The common-password list is empty.")
    return words


def criteria(password):
    """Return (description, passed, advice) for each character rule."""
    size = len(password)
    return [
        ("At least 8 characters", size >= 8, f"Use at least 8 characters (yours has {size})"),
        ("At least 12 characters", size >= 12, f"Use at least 12 characters (yours has {size})"),
        ("Lowercase letter", any(c.islower() for c in password), "Add a lowercase letter"),
        ("Uppercase letter", any(c.isupper() for c in password), "Add an uppercase letter"),
        ("Digit", any(c.isdigit() for c in password), "Add a digit"),
        ("Special character", any(not c.isalnum() for c in password), "Add a special character"),
    ]


def has_repeats(password):
    """True if one character appears 3 or more times in a row."""
    return re.search(r"(.)\1\1", password, re.DOTALL) is not None


def has_sequence(password):
    """True for runs such as abcd, 4321 or qwer. Warning only, not scored."""
    text = password.lower()
    for sequence in SEQUENCES:
        for line in (sequence, sequence[::-1]):
            if any(line[i:i + 4] in text for i in range(len(line) - 3)):
                return True
    return False


def calculate_score(password):
    """Points from scoring_scheme.md, for a password not on the common list."""
    results = [passed for _, passed, _ in criteria(password)]
    length_8, length_12, *types = results
    length_points = 2 if length_12 else 1 if length_8 else 0
    return length_points + sum(types) - (1 if has_repeats(password) else 0)


def get_label(score):
    if score >= 6:
        return "Strong"
    return "Medium" if score >= 4 else "Weak"


def check(password, common):
    """Return (label, score, advice)."""
    if not isinstance(password, str) or not password:
        return "Weak", 0, ["Enter a password"]
    if password.lower() in common:
        return "Weak", 0, ["This password is on the list of very common passwords; "
                           "attackers try these first."]
    score = calculate_score(password)
    # The 8-character line is left out: the 12-character line covers it.
    advice = [tip for _, passed, tip in criteria(password)[1:] if not passed]
    if has_repeats(password):
        advice.append("Avoid 3 or more of the same character in a row")
    if has_sequence(password):
        advice.append("Warning: avoid alphabet, number or keyboard runs")
    return get_label(score), score, advice


def run_cli(common):
    print("Practice program: never type a real password.")
    try:
        with warnings.catch_warnings():
            # Stop instead of showing the password if it cannot be hidden.
            warnings.simplefilter("error", GetPassWarning)
            password = getpass("Password (hidden): ")
    except GetPassWarning:
        sys.exit("Input cannot be hidden here. Run this in a real terminal.")
    except (EOFError, KeyboardInterrupt, UnicodeError):
        sys.exit("\nNo valid input received.")
    label, score, advice = check(password, common)
    print(f"Strength: {label} (score {score}/6)")
    for tip in advice:
        print(" -", tip)


def run_tests(common, path=FOLDER / "test_passwords.csv"):
    """Compare every CSV row. Rows are shown by number, never by password."""
    try:
        with open(path, encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        passed = 0
        for number, row in enumerate(rows, 1):
            label, score, _ = check(row["password"], common)
            expected = row["label_with_example_scheme"], int(row["score"])
            ok = (label, score) == expected
            passed += ok
            print(f"{number:2} {'PASS' if ok else 'FAIL'}  got {label} {score}, "
                  f"expected {expected[0]} {expected[1]}  | {row['notes']}")
    except (OSError, KeyError, ValueError, TypeError, csv.Error) as error:
        sys.exit(f"Cannot run tests: {error}")
    print(f"{passed}/{len(rows)} passed")
    return passed == len(rows)


def run_gui(common):
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title("Password Strength Checker")
    root.minsize(520, 600)
    frame = ttk.Frame(root, padding=20)
    frame.pack(fill="both", expand=True)
    password, show = tk.StringVar(), tk.BooleanVar()

    ttk.Label(frame, text="Password Strength Checker", font=("Segoe UI", 16, "bold")).pack(anchor="w")
    ttk.Label(frame, text="Practice only: never enter a real password.").pack(anchor="w", pady=(0, 10))
    entry = ttk.Entry(frame, textvariable=password, show="•")
    entry.pack(fill="x")
    ttk.Checkbutton(frame, text="Show password", variable=show,
                    command=lambda: entry.config(show="" if show.get() else "•")).pack(anchor="w")
    buttons = ttk.Frame(frame)
    buttons.pack(fill="x", pady=10)
    result = tk.Label(frame, font=("Segoe UI", 14, "bold"))
    bar = tk.Canvas(frame, height=12, bg="#dddddd", highlightthickness=0)
    checklist = tk.Label(frame, justify="left", anchor="w")
    tips = tk.Label(frame, justify="left", anchor="w", wraplength=470)

    def draw(items):
        checklist.config(text="\n".join(f"{'✔' if ok else '✘' if ok is False else '•'}  {name}"
                                        for name, ok in items))

    def names(value, ok_values):
        labels = [name for name, _, _ in criteria(value)]
        labels += ["No 3 repeated characters", "No predictable run", "Not a common password"]
        return list(zip(labels, ok_values))

    def blank_results(*_):
        result.config(text="Score: -", fg="gray")
        bar.delete("all")
        draw(names("", [None] * 9))
        tips.config(text="")

    def on_check(*_):
        value = password.get()
        label, score, advice = check(value, common)
        blank_results()
        result.config(text=f"{label}  |  Score: {score}/6", fg=COLORS[label])
        bar.update_idletasks()
        bar.create_rectangle(0, 0, bar.winfo_width() * score / 6, 12,
                             fill=COLORS[label], width=0)
        if value:
            passed = [ok for _, ok, _ in criteria(value)]
            passed += [not has_repeats(value), not has_sequence(value), value.lower() not in common]
            draw(names(value, passed))
        tips.config(text="Recommendations:\n" + "\n".join(f"- {t}" for t in advice or ["None"]))

    def clear():
        password.set("")
        entry.focus()

    def reset():
        show.set(False)
        entry.config(show="•")
        clear()
        blank_results()

    for text, action in (("Check Password", on_check), ("Clear", clear), ("Reset", reset)):
        ttk.Button(buttons, text=text, command=action).pack(side="left", padx=(0, 8))
    result.pack(anchor="w")
    bar.pack(fill="x", pady=(4, 12))
    checklist.pack(fill="x")
    tips.pack(fill="x", pady=(12, 0))
    password.trace_add("write", blank_results)  # never show results for old input
    entry.bind("<Return>", on_check)
    reset()
    root.mainloop()


def main():
    try:
        common = load_common()
    except (OSError, ValueError) as error:
        # Without the list, common passwords could be rated Strong, so stop.
        message = f"Cannot load common_passwords.txt: {error}"
        if len(sys.argv) == 1:
            try:
                from tkinter import messagebox
                messagebox.showerror("Password Strength Checker", message)
            except Exception:
                pass
        sys.exit(message)
    if "--test" in sys.argv:
        sys.exit(0 if run_tests(common) else 1)
    if "--cli" in sys.argv:
        run_cli(common)
        return
    try:
        run_gui(common)
    except Exception as error:  # no tkinter or no display
        sys.exit(f"Window could not start ({type(error).__name__}). Try: python password_checker.py --cli")


if __name__ == "__main__":
    main()
