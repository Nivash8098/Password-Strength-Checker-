# Password Strength Checker

VirtualWorks Cyber Security Internship, Task 1.

## Introduction and objective
A Python application that scores a password against several security criteria, classifies it and suggests improvements.

## Features
- Tkinter window with hidden input, Show/Hide, checklist, color indicator, Clear and Reset
- Terminal mode with `getpass`
- Common-password, repeated-character and predictable-run detection
- Built-in test of all 21 supplied cases

## Technologies
Python 3 standard library only (`tkinter`, `getpass`, `csv`, `re`, `pathlib`), so no `requirements.txt` is needed.

## Installation
Install Python 3.8 or newer from python.org. On Ubuntu/Debian the window also needs `sudo apt install python3-tk`.

## Running in VS Code
1. Extract the ZIP, then choose File > Open Folder > `Password-Strength-Checker`.
2. Install Microsoft's Python extension.
3. Open Terminal > New Terminal and run:

```
python password_checker.py          # window
python password_checker.py --cli    # hidden terminal input
python password_checker.py --test   # 21 test cases
```
On macOS/Linux use `python3`. Use the terminal for `--cli`, not an output console that cannot hide typing.

## Scoring methodology
Follows `scoring_scheme.md`.
- Empty, or on the common list (case ignored): Weak, 0.
- Length 12+: +2; 8 to 11: +1; under 8: 0.
- Lowercase, uppercase, digit, special character: +1 each.
- 3 or more identical characters in a row: -1.
- 6 = Strong; 4-5 = Medium; 0-3 = Weak.

The supplied scheme has three labels, so Very Weak, Moderate and Very Strong are not used.
Runs such as `abcd` or `qwer` show a warning but do not change the score, so results stay consistent with the scheme.

## Testing results
All cases pass, so there are no differences to explain. Rows follow the order in `test_passwords.csv`.

| Row | Case | Expected | Actual | Result |
|---|---|---|---|---|
| 1 | must be Weak (task check): on the common list | Weak 0 | Weak 0 | PASS |
| 2 | on the common list | Weak 0 | Weak 0 | PASS |
| 3 | keyboard pattern on the common list | Weak 0 | Weak 0 | PASS |
| 4 | swapping letters for symbols does not help: on the list | Weak 0 | Weak 0 | PASS |
| 5 | meets several rules but is on the list | Weak 0 | Weak 0 | PASS |
| 6 | keyboard pattern on the list | Weak 0 | Weak 0 | PASS |
| 7 | common word | Weak 0 | Weak 0 | PASS |
| 8 | empty: press Enter without typing; ask the user to enter a password | Weak 0 | Weak 0 | PASS |
| 9 | long but one character repeated | Weak 2 | Weak 2 | PASS |
| 10 | long but one digit repeated | Weak 2 | Weak 2 | PASS |
| 11 | a date: short and predictable | Weak 3 | Weak 3 | PASS |
| 12 | DISCUSS: a long passphrase scores low on character rules | Weak 3 | Weak 3 | PASS |
| 13 | no special character, under 12 characters | Medium 4 | Medium 4 | PASS |
| 14 | 11 characters: one short of 12 | Medium 5 | Medium 5 | PASS |
| 15 | no digit | Medium 5 | Medium 5 | PASS |
| 16 | no lowercase, no special character | Medium 4 | Medium 4 | PASS |
| 17 | under 12 characters | Medium 5 | Medium 5 | PASS |
| 18 | must be Strong (task check): long and mixed | Strong 6 | Strong 6 | PASS |
| 19 | 12 characters, all four types | Strong 6 | Strong 6 | PASS |
| 20 | 16 characters, all four types | Strong 6 | Strong 6 | PASS |
| 21 | DISCUSS: passes every rule but is an alphabet run | Strong 6 | Strong 6 | PASS |

## The two DISCUSS cases
**Row 12, `mangotreebluewindowsky` (Weak 3).** It has 22 characters but only lowercase letters, giving 2 + 1 points. Its length makes brute force far harder than the label suggests, although dictionary-word attacks reduce that advantage. Counting character types undervalues long passphrases.

**Row 21, `Abcdefghijk1!` (Strong 6).** It passes every rule, but is mostly an alphabet run that attackers would guess early. The score overrates it; the checker adds a warning.

Judging both properly needs an estimate of guessing difficulty (dictionary words, sequences, substitutions and breached-password lists), for example with a tool such as zxcvbn.

## Sample output
Terminal mode, with a made-up password typed at the hidden prompt:
```
Password (hidden): 
Strength: Medium (score 4/6)
 - Use at least 12 characters (yours has 10)
 - Add a special character
```

## Security considerations
- **Never enter a real password** into a practice or demonstration program.
- Passwords are not printed, logged or saved. `--test` identifies cases by row number.
- `--cli` stops if the input cannot be hidden.
- Show password reveals it on screen, so check who can see it.
- Python cannot guarantee that a password is wiped from memory.
- If the common list is missing, the program stops rather than give a misleading rating.
- A Strong result does not guarantee safety. Use a unique password for each account, a password manager and multi-factor authentication.

## Conclusion
The checker reproduces all 21 expected results and shows the limit of rule-based scoring: character variety is not the same as being hard to guess.
