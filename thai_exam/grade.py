"""Grade answers.csv against the ThaiExam answer key and print the scores.

Download the *_test.jsonl files from
https://huggingface.co/datasets/typhoon-ai/thai_exam
(revision cccc569b93d24a0d156dd772e0db7aa15bcd2b39), then run:

    python grade.py path/to/folder/with/jsonl/files
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

EXAMS = ["onet", "ic", "tgat", "tpat1", "a_level"]


def main(data_dir):
    answers = defaultdict(dict)
    with open(Path(__file__).with_name("answers.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            answers[row["exam"]][int(row["question"])] = row["answer"]

    accuracies, total_correct, total = [], 0, 0
    for exam in EXAMS:
        path = next(Path(data_dir).rglob(f"{exam}_test.jsonl"))
        lines = path.read_text(encoding="utf-8").split("\n")
        questions = [json.loads(line) for line in lines if line.strip()]
        if set(answers[exam]) != set(range(1, len(questions) + 1)):
            sys.exit(f"{exam}: answers do not match the {len(questions)} questions")

        subjects = defaultdict(lambda: [0, 0])
        for number, question in enumerate(questions, 1):
            key = str(question["answer"]).strip().lower()
            subjects[question["subject"]][0] += answers[exam][number] == key
            subjects[question["subject"]][1] += 1

        correct = sum(c for c, _ in subjects.values())
        accuracies.append(correct / len(questions))
        total_correct += correct
        total += len(questions)
        detail = ", ".join(f"{s} {c}/{n}" for s, (c, n) in subjects.items())
        print(f"{exam}: {correct}/{len(questions)} = {accuracies[-1]:.1%} ({detail})")

    print(f"Average of the five exams: {sum(accuracies) / len(accuracies):.1%}")
    print(f"All questions: {total_correct}/{total} = {total_correct / total:.1%}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
