# Daily builds

## 01 / PaperCheck

Catch broken multiple-choice questions before printing an exam. PaperCheck runs locally with Python 3.9+ and uses only the standard library.

### Try it

    python3 papercheck.py demo.json
    python3 -m unittest -v

The second question deliberately contains two errors. The command reports both and exits with status 1.

    Q2: option C duplicates B
    Q2: answer must be A to C
    2 issue(s)

Replace the last option with "10 g" and set the answer to "B" to get a clean report.

### Input

Use a UTF-8 JSON array. Each question needs non-blank question text, 2–26 string options and one letter answer, starting at A. Lowercase keys work too.

    [{"question":"What is 2³?", "options":["6","8"], "answer":"B"}]

PaperCheck compares options after normalizing Unicode and spacing. It preserves case and superscripts so x², X² and x2 remain distinct. It checks structure only. A teacher still needs to verify the correct answer and explanation.

Exit status 0 means clean, 1 indicates validation issues and 2 indicates unreadable input or invalid JSON. No network or student data required.
