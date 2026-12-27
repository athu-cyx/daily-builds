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

## 02 / QuizLens

Which questions need review after a quiz? QuizLens reads anonymous responses
offline and reports accuracy, skips and the most frequent wrong choices.
It uses only the Python 3.9+ standard library.

### Run the synthetic example

    python3 quizlens.py responses.csv
    python3 -m unittest -v

    Q1  2/4 (50.0%)  skipped 0  top wrong B/C (1 each)
    Q2  1/4 (25.0%)  skipped 0  top wrong D (2)
    Q3  3/4 (75.0%)  skipped 1  top wrong -

Start with Q2. Twice as many responses picked D as picked the key B.
Check the wording and discuss why D might seem plausible.

### CSV format

Use one column per question. The first row holds the answer key (A–D).
Each following row holds one response with the same number of columns.
Omit headers, names and IDs. Use UTF-8. Case and surrounding spaces are ignored.
Leave skipped cells empty (use "" for a single skipped question on a one-column quiz).

Accuracy uses all responses, including skips. Skips never count as a wrong
choice in the ranking. Ties appear alphabetically and a dash means nobody
selected a wrong option. Invalid files exit with status 2 without a partial report.

### Explore the results offline

    python3 quizlens.py responses.csv --html review.html

Open the new file in a browser. The synthetic example has 50% overall accuracy
(6 correct out of 12 answers) and one skip. Q2 appears first at 25% accuracy.
Select its bar or press Enter on the row to see the key and A–D counts.

The report sorts by accuracy, preserving question order on ties. It contains
aggregate counts and the answer key, so keep it with the instructor until
the quiz closes. No network, JavaScript or external assets are needed.
Choose a fresh filename each time. Existing files are never overwritten.
Omit --html for the original text report.

## 03 / FormPair

Make two disjoint exam forms with the same marks and question count in
each topic. FormPair works offline with Python 3.9+ and the standard library.

### Run the synthetic bank

    python3 formpair.py bank.csv
    python3 -m unittest -v

Each row shows the question ID to put in the same slot on each paper.

    Topic | Marks | Form A | Form B
    Algebra | 2 | A2 | A1
    Algebra | 2 | A3 | A4
    Geometry | 1 | G2 | G1
    Geometry | 1 | G3 | G4
    Probability | 2 | P1 | P2
    Per form | Questions 5 | Marks 8
    Expected marks A 4.64, B 4.64, gap 0.00

Putting the harder question from every pair on A would leave a 0.30-mark
gap. Switching A1 with A2 and G1 with G2 closes that gap in this example.

### Prepare a bank

Use a UTF-8 CSV with the exact header in [bank.csv](bank.csv). Use unique
question IDs (case-insensitive), consistent topic spelling (case-sensitive),
whole marks from 1 to 100 and a whole success percentage from 0 to 100.
Use aggregate rates from comparable quizzes. Keep names and individual
responses out of the bank. Each topic and mark value combination needs
an even number of items. The bank limit is 2,000 marks across both forms.
Invalid input exits with status 2 before printing any assignment.

### How the split works

Within each topic and mark value, the tool sorts by success rate and pairs
neighbours, breaking ties by ID. It gives one item from each pair to each
form. Expected marks are the sum of marks times success probability,
assuming full credit or zero. A subset-sum calculation in hundredths of
a mark finds the smallest possible gap for these fixed pairs. The tests
compare the result with exhaustive search on 96 small synthetic banks.

Equal estimates do not prove two exams are equally difficult. Check the
actual wording, topic coverage, solution time and answer keys before use.
