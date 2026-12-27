# How well does Claude do on Thai exams?

**Claude Opus 5.6 averaged 87.9% on ThaiExam, getting 496 of 565 questions right.** The best model on Stanford's HELM leaderboard, Claude 3.5 Sonnet, averaged 75.1% in September 2024. The two were tested differently, so treat the gap as a rough guide.

[ThaiExam](https://huggingface.co/datasets/typhoon-ai/thai_exam) is a set of five Thai multiple-choice exams, introduced in the [Typhoon paper](https://arxiv.org/abs/2312.13951).

## The exams

| Exam | Who takes it | What it tests | Questions |
|---|---|---|---|
| **O-NET** (Ordinary National Educational Test) | Students finishing school | Core school curriculum | 162 |
| **IC** (Investment Consultant) | Finance professionals seeking a licence | Markets, products, risk and regulation | 95 |
| **TGAT** (Thai General Aptitude Test) | University applicants | Reasoning, plus workplace and life skills | 65 |
| **TPAT-1** (Thai Professional Aptitude Test 1) | Applicants to medicine and related degrees | Medical ethics and quantitative reasoning | 116 |
| **A-Level** (Applied Knowledge Level) | University applicants | Applying school subjects | 127 |

The descriptions are general background, not checked against the exam bodies' websites. The dataset doesn't cover every part of the real exams.

## Results by subject

| Exam | Score | Margin | By subject |
|---|---|---|---|
| O-NET | 93.8% | ±3.7 | Maths 16/16, science 19/20, Thai 59/63, social studies 58/63 |
| IC | 94.7% | ±4.5 | Level 1 44/45, level 2 25/25, level 3 21/25 |
| TGAT | 90.8% | ±7.0 | Critical and logical thinking 19/22, future workforce skills 40/43 |
| TPAT-1 | 75.0% | ±7.9 | Quantitative 35/38, medical ethics 52/78 |
| A-Level | 85.0% | ±6.2 | Social studies 47/49, science 27/29, maths 16/18, Thai 18/31 |
| **Average** | **87.9%** | | 496/565 questions |

The margin is an approximate 95% range in percentage points. It reflects only the number of questions, not the other limits below.

## Analysis

- **Two subjects account for most of the errors.** Medical ethics (26 wrong) and A-Level Thai (13 wrong) make up 39 of the 69 mistakes. Everything else together was 426/456, or 93.4%.
- **Maths and science held up well in Thai.** Across O-NET, A-Level and TPAT-1's quantitative part, 113 of 121 were right (93.4%).
- **Thai as a subject depends on the exam.** O-NET Thai was 59/63 (94%), but A-Level Thai was only 18/31 (58%). Understanding questions written in Thai is a different skill from answering harder questions about the Thai language.
- **Medical ethics is hard to score.** Several answers can be defensible while only one is keyed as correct, so some of these errors may be differences in judgement.
- **TGAT is the easiest exam for most models.** Even small models that average below 50% often reach 60% to 70% on it, probably because it relies more on general reasoning than on Thai knowledge.
- **Tuning for Thai helped open models compete.** In HELM's results, the Thai-tuned Typhoon 1.5X 70B (61.7%) came close to GPT-4o (63.3%).

### What this says about token counts

Thai takes [about twice as many tokens as English](../README.md#results) on current Claude models. This result shows that a high token count doesn't stop a model from scoring well on short Thai questions.

It doesn't show whether Thai scores are *lower* than they would be in English, because ThaiExam has no matching English version. It also doesn't test long contexts, where extra tokens are more likely to matter.

## Comparison with other models

All scores are percentages. The same numbers are in [leaderboard.csv](leaderboard.csv).

| Model | Source | Average | O-NET | IC | TGAT | TPAT-1 | A-Level |
|---|---|---|---|---|---|---|---|
| **Claude Opus 5.6** | **This run** | **87.9** | **93.8** | **94.7** | **90.8** | **75.0** | **85.0** |
| Claude 3.5 Sonnet (20240620) | HELM | 75.1 | 73.5 | 87.4 | 83.1 | 64.7 | 66.9 |
| Claude 3 Opus (20240229) | HELM | 68.6 | 66.7 | 76.8 | 80.0 | 59.5 | 59.8 |
| Gemini 1.5 Pro (001) | HELM | 64.7 | 61.1 | 68.4 | 73.8 | 59.5 | 60.6 |
| Qwen2 Instruct (72B) | HELM | 63.8 | 60.5 | 72.6 | 70.8 | 55.2 | 59.8 |
| GPT-4o (2024-05-13) | HELM | 63.3 | 63.6 | 63.2 | 75.4 | 54.3 | 59.8 |
| Typhoon 1.5X instruct (70B) | HELM | 61.7 | 61.1 | 69.5 | 69.2 | 56.9 | 52.0 |
| GPT-4 (0613) | Paper | 60.2 | 53.1 | 65.8 | 76.7 | 49.1 | 56.4 |
| Gemini 1.5 Flash (001) | HELM | 59.8 | 58.0 | 66.3 | 67.7 | 53.4 | 53.5 |
| Typhoon v1.5 Instruct (72B) | HELM | 59.5 | 58.0 | 71.6 | 69.2 | 50.9 | 48.0 |
| Claude 3 Sonnet (20240229) | HELM | 57.9 | 48.8 | 67.4 | 73.8 | 50.9 | 48.8 |
| GPT-4 Turbo (2024-04-09) | HELM | 57.5 | 53.7 | 61.1 | 70.8 | 49.1 | 52.8 |
| Llama 3 Instruct (70B) | HELM | 56.8 | 50.6 | 65.3 | 69.2 | 52.6 | 46.5 |
| Claude 3 Haiku (20240307) | HELM | 53.9 | 50.6 | 60.0 | 70.8 | 47.4 | 40.9 |
| Qwen1.5 Chat (72B) | HELM | 53.8 | 45.1 | 63.2 | 69.2 | 54.3 | 37.0 |
| SambaLingo-Thai-Chat-70B | HELM | 51.8 | 44.4 | 60.0 | 67.7 | 45.7 | 40.9 |
| Typhoon 1.5X instruct (8B) | HELM | 49.3 | 46.3 | 43.2 | 69.2 | 49.1 | 38.6 |
| Sailor Chat (14B) | HELM | 48.5 | 50.0 | 47.4 | 64.6 | 38.8 | 41.7 |
| Typhoon v1.5 Instruct (8B) | HELM | 47.9 | 45.1 | 41.1 | 69.2 | 46.6 | 37.8 |
| SeaLLM v2.5 (7B) | HELM | 47.8 | 46.3 | 50.5 | 63.1 | 43.1 | 36.2 |
| Gemini 1.0 Pro (002) | HELM | 47.7 | 43.8 | 46.3 | 69.2 | 40.5 | 38.6 |
| GPT-3.5 | Paper | 46.0 | 41.6 | 44.4 | 68.9 | 39.7 | 35.5 |
| Typhoon-7B | Paper | 44.2 | 37.9 | 39.3 | 70.0 | 41.4 | 32.4 |
| Typhoon (7B) | HELM | 42.3 | 37.7 | 38.9 | 64.6 | 38.8 | 31.5 |
| Qwen1.5 Chat (7B) | HELM | 41.6 | 32.1 | 38.9 | 63.1 | 41.4 | 32.3 |
| Sailor Chat (7B) | HELM | 39.3 | 35.8 | 38.9 | 63.1 | 31.0 | 27.6 |
| GPT-3.5 Turbo (0125) | HELM | 39.2 | 27.2 | 37.9 | 66.2 | 41.4 | 23.6 |
| Command R Plus | HELM | 37.9 | 31.5 | 28.4 | 60.0 | 47.4 | 22.0 |
| OpenThaiGPT v1.0.0 (13B) | HELM | 37.8 | 30.2 | 36.8 | 58.5 | 32.8 | 30.7 |
| SeaLLM v2 (7B) | HELM | 37.7 | 29.0 | 34.7 | 61.5 | 41.4 | 22.0 |
| Mixtral Instruct (8x22B) | HELM | 37.7 | 25.3 | 32.6 | 63.1 | 42.2 | 25.2 |
| Command R | HELM | 37.7 | 30.2 | 38.9 | 61.5 | 37.9 | 19.7 |
| SambaLingo-Thai-Chat | HELM | 33.6 | 30.9 | 28.4 | 55.4 | 26.7 | 26.8 |
| Mistral Instruct v0.3 (7B) | HELM | 32.0 | 29.6 | 24.2 | 53.8 | 31.0 | 21.3 |
| OpenThaiGPT v1.0.0 (7B) | HELM | 31.2 | 26.5 | 25.3 | 49.2 | 31.9 | 22.8 |
| Mixtral Instruct (8x7B) | HELM | 30.0 | 21.0 | 26.3 | 44.6 | 35.3 | 22.8 |
| SEA-LION Instruct (7B) | HELM | 20.2 | 18.5 | 16.8 | 30.8 | 12.1 | 22.8 |
| Llama 3 Instruct (8B) | HELM | 19.8 | 19.1 | 21.1 | 18.5 | 18.1 | 22.0 |
| Average human | Paper | – | 31.8 | – | 47.2 | 40.6 | – |

- **HELM** rows are from the [HELM ThaiExam leaderboard](https://crfm.stanford.edu/helm/thaiexam/latest/#/leaderboard), v1.0.0, dated 4 September 2024. Its question counts match this run on all five exams.
- **Paper** rows are from the [Typhoon paper](https://arxiv.org/abs/2312.13951), which used an earlier version of the dataset with 640 questions, including English sections. They are not directly comparable.

## Method

1. **Model:** Claude Opus 5.6 at low effort, in a Claude Code session on 27 December 2026. No API calls were made.
2. **Questions:** the test files from dataset revision `cccc569b93d24a0d156dd772e0db7aa15bcd2b39`, with the answer key removed before the model saw them.
3. **Answering:** many questions per page, with no worked examples, lookups, calculator or code.
4. **Grading:** all 565 answers were fixed first, then graded once by script against the published key. None were changed afterwards.

To check the grading, download the `*_test.jsonl` files from the dataset and run:

```
python grade.py path/to/folder/with/jsonl/files
```

Every answer is in [answers.csv](answers.csv). Question text and the answer key are left out; they are in the dataset.

## Limits

- **The model may have seen the questions.** They have been public with their answers since 2024, before the model's training cutoff. It also got some garbled questions right by guessing.
- **The method differs from HELM's.** HELM gave each model five worked examples and scored exact matches. This run answered in batches without examples.
- **It is a single run,** and the same model sat the exam, ran the test and drafted this analysis.
- **Some questions are flawed.** A-Level questions 75 and 77 appear to have a wrong key, and 95 has three identical options. All three are counted as wrong here.
- **HELM's results are from 2024,** so they don't show how other current models would do.
