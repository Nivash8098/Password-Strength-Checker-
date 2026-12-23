# Example scoring scheme (one possible design)

1. Empty password: Weak ("Enter a password").
2. On the common list (compare in lower case): Weak, whatever else it has. Advice: "This password is on the list of
   very common passwords; attackers try these first."
3. Otherwise add points:
   - length 12 or more: +2; 8 to 11: +1; under 8: 0
   - a lowercase letter: +1; an uppercase letter: +1; a digit: +1; a special character (anything not a letter or digit): +1
   - 3 or more of the same character in a row (aaa, 111): -1
4. Label: 6 points = Strong; 4-5 = Medium; 0-3 = Weak.
5. Advice: one specific line for every rule the password misses, for example
   "Add an uppercase letter", "Use at least 12 characters (yours has 9)".

test_passwords.csv shows the label and the score this scheme gives for each test password.

Two rows are marked DISCUSS. A long all-lowercase passphrase scores low, although length matters most for real
strength; "Abcdefghijk1!" passes every rule but is a simple pattern. Explain in your README what your checker would
need to judge these better (for example estimating guessing difficulty instead of counting character types).
