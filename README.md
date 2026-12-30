# Why lower-resource languages can cost more and perform worse

A lower-resource language is one with less text available for training AI models than a language such as English. Thai is the lower-resource example here. This project counts how many tokens the same text takes in English, Thai and Chinese on six Claude models, and sets the results beside published research.

- **Cost, measured here:** on current Claude models, Thai takes about twice as many tokens as English, so the same text costs about twice as much to send. Chinese takes about the same as English.
- **Performance, from other studies:** research on other models found that speakers of many languages pay more for worse results [[16]](#ref-16), and that the accuracy gap between languages with much and little data grows with longer text [[7]](#ref-7). This project did not test how well Claude answers in any language.
- **Why, not settled:** having less training data is a likely reason for both, but these studies show a link, not a proven cause. Thai is the only language here with far less web text than English and Chinese, so these counts alone can't show a pattern across lower-resource languages.

To explore the counts yourself, try the [Language Cost Meter](#language-cost-meter).

## Context

### Tokens

**Tokens** are the chunks of text a model reads and writes. A token can be a whole word, part of a word, a character, or part of a character, so one word is not always one token.

**Languages differ** because a tokenizer learns common chunks from sample text. Languages that appear often tend to get longer chunks, and so need fewer tokens. Thai has no spaces between words and uses combining vowel and tone marks. Chinese puts more meaning into each character, so it can use more tokens per character but still need few per sentence.

#### Example: one sentence in three languages

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/split-languages-dark.svg">
  <img src="charts/split-languages-light.svg" alt="You like coffee, split into tokens on current Claude models. English: You, like, c, off, ee, full stop, 6 tokens. Thai: 12 tokens in four groups that do not match its three words. Chinese: 10 tokens, one for the first character and the full stop and two for each other character.">
</picture>

*Source: estimated from this project's token counts, 27 December 2026.*

- **English** mostly splits at words, but "coffee" becomes three pieces.
- **Thai** has three words here, คุณ (you), ชอบ (like) and กาแฟ (coffee), but the splits don't follow them. Several single letters take more than one token.
- **Chinese** takes one token for 你 (you) and two for each of the other characters, so some boundaries fall inside a character.

#### Example: one sentence on two models

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/split-models-dark.svg">
  <img src="charts/split-models-light.svg" alt="You like coffee, split into tokens. Opus 5.6: You, like, c, off, ee, full stop, 6 tokens. Opus 4.6: You, like, coffee, full stop, 4 tokens.">
</picture>

*Source: estimated from this project's token counts, 27 December 2026.*

The older tokenizer keeps "coffee" whole, while the newer one splits it. The Thai and Chinese versions gave the same counts at every cut on both models.

**How the boundaries were found:** Claude's API returns only the number of tokens, not where they start and end. Each sentence was cut at every position, and a cut was kept as a boundary where the counts of the two halves added up to the count of the whole. This is an estimate. The split between "off" and "ee" is the least certain, because it was inferred from how the count grew letter by letter.

#### Grammar

**Grammar matters too.** English often changes the verb or adds helper words, while Thai and Chinese keep the verb and use time words or particles:

| | English | Thai | Chinese |
|---|---|---|---|
| Statement | You like coffee. | คุณชอบกาแฟ | 你喜欢咖啡。 |
| Question | **Do** you like coffee? | คุณชอบกาแฟ**ไหม** | 你喜欢咖啡**吗**？ |
| Habit | I **eat** rice every day. | ฉัน**กิน**ข้าวทุกวัน | 我每天**吃**米饭。 |
| Past | I **ate** rice yesterday. | เมื่อวานฉัน**กิน**ข้าว | 我昨天**吃**了米饭。 |
| Future | I **will eat** rice tomorrow. | พรุ่งนี้ฉันจะ**กิน**ข้าว | 我明天**吃**米饭。 |

These few examples illustrate the idea. They don't prove a general rule.

### What tokens cost

The Claude API charges per token, so the price of a request depends on how many tokens the text becomes, not on how many words it has:

```
cost = input tokens x input price + output tokens x output price
```

| Model | Input, per 1M tokens | Output, per 1M tokens | Input tokens for $1 | Context window |
|---|---|---|---|---|
| Fable 5.2 | $8.00 | $40.00 | 125,000 | 1M |
| Opus 5.6 | $4.00 | $20.00 | 250,000 | 1M |
| Sonnet 5.6 | $2.00 | $10.00 | 500,000 | 1M |
| Haiku 5.5* | $0.10 | $0.50 | 10,000,000 | 1M |
| Opus 4.6 | $5.00 | $25.00 | 200,000 | 1M |
| Haiku 4.5 | $1.00 | $5.00 | 1,000,000 | 200K |

*\* Haiku 5.5 costs $0.50 for input and $2.50 for output when a prompt is over 100,000 tokens.*

Prices are from the [pricing page](https://platform.claude.com/docs/en/about-claude/pricing) [[1]](#ref-1) and context sizes from the [models page](https://platform.claude.com/docs/en/models/overview) [[2]](#ref-2), both checked on 27 December 2026.

- **Output costs five times as much as input** on all six models. A model's thinking is billed as output.
- **Prompt caching** makes repeated input much cheaper. Reading from the cache costs 2.5% to 10% of the input price, depending on the model, but saving text to it costs more than normal input.
- **Batch processing** halves both prices for work that can wait.

### Context windows

The [context window](https://platform.claude.com/docs/en/build-with-claude/context-windows) [[3]](#ref-3) is a model's working memory for one request. Everything counts towards it: the system prompt, tools, conversation history, files, and the new reply, including its thinking.

- **How big it is:** Anthropic estimates that 1M tokens is about 555,000 words on the newer tokenizer and about 750,000 on the older one.
- **How it fills:** the API normally keeps no memory between requests, so the whole conversation is sent again each turn. If every turn adds 1,000 tokens, turn 10 sends about 10,000 tokens, and the ten turns together send about 55,000.
- **What happens when it is full:** a prompt that is too long is rejected. If the window fills while the model is replying, the reply stops early.
- **Bigger isn't always better:** accuracy and recall can fall as the context grows, even before it is full.
- **How to manage it:** compaction frees space by summarising older messages. Prompt caching lowers the price but does not free space.

### Does using more tokens lower quality?

Often yes, but gradually, and the token count is not the only cause. Quality tends to fall as a context gets longer, so a language that needs more tokens can get there with less actual content. For short requests, the extra tokens probably matter little.

**What more tokens do**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/conversation-dark.svg">
  <img src="charts/conversation-light.svg" alt="Line chart. If each turn adds 1,000 tokens in English, a 1M-token window fills at turn 1,000 in English and turn 482 in Thai.">
</picture>

*Source: calculated from this project's counts in [results.csv](results.csv).*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/conversation-cost-dark.svg">
  <img src="charts/conversation-cost-light.svg" alt="Bar chart of input cost for a 100-turn chat on Opus 5.6 without caching: English $20.20, Thai $41.87, Chinese $20.35.">
</picture>

*Source: calculated from this project's counts in [results.csv](results.csv) and Anthropic's prices [[1]](#ref-1).*

These two charts are calculated, not measured. They assume the ratios from this test hold for a whole conversation, and leave out the cost of replies. Prompt caching would lower the cost for every language.

- **Accuracy gets less reliable.** A [study of 18 models](https://research.trychroma.com/context-rot) [[4]](#ref-4) found this as input grew, even on simple tasks. Irrelevant text made it worse. In [a test of long chat histories](https://arxiv.org/abs/2410.10813) [[5]](#ref-5), chat assistants and long-context models were about 30% less accurate at remembering information spread across many conversations.
- **Details get missed.** Models tend to use information at the start or end of a long input better than information in the middle [[6]](#ref-6).
- **Less content fits,** so older messages have to be summarised or dropped sooner, and details can be lost.

**Whether this affects some languages more**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/language-gap-dark.svg">
  <img src="charts/language-gap-light.svg" alt="Bar chart. Accuracy gap between the five languages with most and least data: 11 points at 8K tokens, 34 points at 128K tokens.">
</picture>

*Source: Kim et al. (2025) [[7]](#ref-7).*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/language-accuracy-dark.svg">
  <img src="charts/language-accuracy-light.svg" alt="Bar chart of accuracy at 64K and 128K tokens: Polish 88%, English 83.9%, Chinese 62.1%.">
</picture>

*Source: Kim et al. (2025) [[7]](#ref-7).*

- **The gap grows with length.** In a [26-language benchmark](https://arxiv.org/abs/2503.01996) [[7]](#ref-7), the accuracy gap between the five languages with the most data and the five with the least grew from 11 points at 8K tokens to 34 points at 128K. Data here means the size of each language's Wikipedia.
- **Splitting words into more pieces is linked to worse results.** [Another multilingual study](https://arxiv.org/pdf/2409.18006) [[8]](#ref-8) found that models did better on long contexts when text was split less.
- **Token count doesn't explain everything.** The 26-language benchmark also compared languages using the same amount of information instead of the same number of tokens, and the gaps remained. Training data is a likely reason.
- **A low token count doesn't guarantee quality.** In that benchmark, English came 6th and Chinese 4th from last, partly because models often said an answer was missing when it was there.

No direct test of Thai was found. The benchmark did not test Claude, and most of these studies were read only in part, so current Claude models may behave differently.

**What helps**

- Send only the relevant text.
- Put long documents first and the question at the end, as Anthropic recommends for long prompts [[9]](#ref-9).
- Start a new chat for a new topic, or summarise long ones.
- For long material in a language that uses many tokens, work in sections and check important details.

### How much is lost by compressing?

Compressing means shortening or summarising a long context so it fits. It can help or hurt, depending on what gets removed, so there is no single loss figure:

| What was measured | Result |
|---|---|
| [Removing irrelevant text before a question](https://arxiv.org/abs/2310.06839) [[10]](#ref-10) | Up to 21.4% better, with about 4x fewer tokens |
| [Shortening prompts by up to 20x](https://www.microsoft.com/en-us/research/blog/llmlingua-innovating-llm-efficiency-with-prompt-compression/) [[11]](#ref-11) | About 1.5 points lower on maths problems |
| [Summarising long agent tasks](https://arxiv.org/abs/2610.31778) [[12]](#ref-12) | Little measurable effect on two models with 1M-token windows, but methods that discarded more cost some models up to 20 points |
| [Keeping the user's side instructions](https://arxiv.org/abs/2608.11242) [[13]](#ref-13), such as "do not delete any emails until I confirm" | Only 17% survived on average |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/compression-dark.svg">
  <img src="charts/compression-light.svg" alt="Bar chart. Rules kept: 17% with an ordinary summary, over 90% when stored separately. Emails deleted without approval: 0 of 100 sessions before summarising, 30 of 100 after.">
</picture>

*Source: Wang et al. (2026) [[13]](#ref-13).*

The first two tested older models and shorten the prompt automatically. The last two test what happens when a chat or agent summarises its own history.

- **Facts and progress often survive, but rules often don't.** In the side-instructions study, an agent deleted emails without approval in 30 of 100 sessions after its history was summarised, and in none before.
- **Summaries can be wrong, not just incomplete.** [Another study](https://arxiv.org/abs/2611.25673) [[14]](#ref-14), which included Claude models, found that open problems were sometimes recorded as solved.
- **Repeating it adds up.** In the agent study, more rules were lost each time the history was summarised again.
- **Keeping rules separate helps.** Storing side instructions outside the summary kept over 90% of them. In practice, put important rules in the system prompt or a file, and repeat them after a summary.

A language that needs more tokens reaches the limit sooner, so its conversations would be summarised sooner and more often. That could mean more loss, but this is an inference: no study testing it was found. These papers were read mainly as abstracts.

### Earlier research

Most of these studies used older, non-Claude tokenizers, so they don't predict this script's results. Some were read only as abstracts.

- **Length:** the same text can differ by up to about 15x between languages in some tokenizers ([Petrov et al., 2023](https://arxiv.org/abs/2305.15425) [[15]](#ref-15)).
- **Cost:** a study of 22 languages found that speakers of many languages pay more for worse results ([Ahia et al., 2023](https://aclanthology.org/2023.emnlp-main.614/) [[16]](#ref-16)).
- **Quality:** more tokens per word went with lower accuracy in all 50 model and subject pairs tested, 12 of them significant after correction ([Lundin et al.](https://arxiv.org/html/2509.05486) [[17]](#ref-17)). This is a correlation: languages with more tokens per word also tend to have less training data. The study covered African languages, not Thai or Chinese.
- **Thai:** GPT-2's tokenizer needed 3.8x more tokens for Thai than a small Thai-trained one (earlier work cited in the [Typhoon paper](https://arxiv.org/html/2312.13951v1) [[18]](#ref-18)).
- **Chinese:** splitting characters into smaller parts gave shorter sequences with similar task performance ([Si et al.](https://arxiv.org/abs/2106.00400) [[19]](#ref-19)).

#### Training data

No language breakdown was found for Claude's training data. Public web data gives a rough idea of how much text exists:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/web-data-dark.svg">
  <img src="charts/web-data-light.svg" alt="Bar chart. Share of Common Crawl web pages: English 44.19%, Chinese 4.42%, Thai 0.35%.">
</picture>

*Source: Common Crawl (2026) [[20]](#ref-20).*

- **Web pages:** the chart shows [Common Crawl](https://commoncrawl.github.io/cc-crawl-statistics/plots/languages) [[20]](#ref-20), a public web archive that many AI models draw on.
- **One model's training data:** [Llama 2](https://arxiv.org/abs/2307.09288) [[21]](#ref-21) was trained on 89.70% English and 0.13% Chinese. Thai was not listed. These shares are as reproduced in a later paper [[22]](#ref-22).
- **Open datasets:** [FineWeb](https://huggingface.co/datasets/HuggingFaceFW/fineweb) [[23]](#ref-23) has about 18.5 trillion tokens of English. [FineWeb2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) [[24]](#ref-24) has about 544 billion words of Chinese and 25 billion of Thai.

#### Scaling loss (illustration only)

A scaling law predicts how good a model gets as it grows and sees more data. This is a [corrected fit](https://arxiv.org/html/2404.10102v2) [[25]](#ref-25) of the Chinchilla scaling law [[26]](#ref-26):

```
L  =  E       +  A / N^α           +  B / D^β
L  =  1.8172  +  482.01 / N^0.3478  +  2085.43 / D^0.3658
```

- **`L` (loss)** is how badly the model predicts the next token, on average. Lower is better.
- **`N` (parameters)** is the model's size: how many adjustable numbers it has. Here it is 7 billion.
- **`D` (training tokens)** is how much text the model learns from. This is the only value that differs by language here.
- **`E` (the floor)** is the loss that remains however large the model and data get, because language is never fully predictable.
- **`A` and `α` (alpha)** set how much loss comes from the model being too small, and how fast that shrinks as it grows. At 7 billion parameters this adds 0.18.
- **`B` and `β` (beta)** do the same for having too little data. This adds 0.03 for English, 0.11 for Chinese and 0.33 for Thai.

`E`, `A`, `B`, `α` and `β` were found by fitting the formula to real training runs. `N` and `D` are the values you choose.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/scaling-loss-dark.svg">
  <img src="charts/scaling-loss-light.svg" alt="Line chart of predicted loss falling as training tokens increase, levelling off near 2.00. Thai 2.33 at about 25 billion, Chinese 2.11 at about 544 billion, English 2.03 at about 18.5 trillion.">
</picture>

*Source: calculated with the formula from Besiroglu et al. (2024) [[25]](#ref-25), using data amounts from FineWeb [[23]](#ref-23) and FineWeb2 [[24]](#ref-24).*

- **Each extra token helps less.** Ten times more data cuts the data part of the loss by about 57%, and doubling it cuts it by about 22%.
- **More data helps Thai most.** Doubling it would lower Thai's predicted loss by about 0.07, against less than 0.01 for English.
- **The loss gap is much smaller than the data gap.** English has hundreds of times more text than Thai, but the predicted loss differs by only about 0.3.

These are predictions, not measurements, and they are rough:

- The formula was fitted on 5 billion to 500 billion training tokens. English is far beyond that range, and Chinese is just past it.
- The amounts are FineWeb tokens for English but FineWeb2 words for Thai and Chinese, treated as if they were the same unit.
- The fit comes from Chinchilla's mostly English training runs, and ignores what models carry over between languages.
- Loss per token can't be compared directly when languages are split differently. The [ATLAS study](https://arxiv.org/html/2510.22037v2) [[27]](#ref-27) uses a vocabulary-insensitive loss for this reason.
- They say nothing about Claude, whose size and training data are not public.

## Method

1. **Texts:** 17 items, each written in English, Thai and Chinese: 4 single words and 13 sentences with different grammar, such as questions, passives, comparisons and conditionals. The particle and time sentences change one small piece at a time.
2. **Models:** six Claude models. The [docs](https://platform.claude.com/docs/en/build-with-claude/token-counting) [[28]](#ref-28) say Claude 4.7 and later use a newer tokenizer that produces roughly 30% more tokens, depending on the content, so two older models are included for comparison.
3. **Counting:** each text is sent on its own to Claude's token counting endpoint, which returns the number of input tokens without generating a reply.
4. **Removing overhead:** Each count includes about 7 or 8 tokens of message formatting, which would swamp a one-word text. For each model, the script counts a message that is only a full stop (`.` for English and Thai, `。` for Chinese), assumes it is one token, and subtracts the rest. Chinese is measured separately because the older tokenizer adds one more formatting token before Chinese text. Repeating each sentence several times and working backwards gave the same overhead for every English and Chinese sentence and for most Thai ones. Adjusted counts are still approximate.
5. **Repeat check:** the whole run was done twice, with identical results.

English and Chinese sentences end with punctuation. Thai normally doesn't, so the Thai sentences have slightly less to count.

To reproduce the results, install `requirements.txt`, set up Claude API credentials and run `python compare_tokens.py`. The texts and models are listed at the top of the script.

## Results

Run on 27 December 2026. Totals for all 17 texts, with message overhead removed:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/totals-dark.svg">
  <img src="charts/totals-light.svg" alt="Bar chart of total tokens. Newer tokenizer: English 137, Thai 284, Chinese 138. Older tokenizer: English 93, Thai 284, Chinese 138.">
</picture>

*Source: this project's counts in [results.csv](results.csv).*

- **Thai needs about twice as many tokens as English** on current models (2.07x). Chinese needs about the same as English (1.01x). On the older tokenizer the ratios were 3.05x and 1.48x.
- **The model only matters through its tokenizer.** All four newer models gave identical counts on every text, and so did both older ones.
- **The newer tokenizer raised only the English counts**, by 47% on these short texts. Every Thai and Chinese text kept the same count. The gap between languages narrowed because English went up, not because Thai or Chinese went down.
- **One word is not always one token.** "water" and 水 take one token each, but น้ำ takes five.

Text by text, on current models:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/per-text-dark.svg">
  <img src="charts/per-text-light.svg" alt="Bar chart of tokens for each of the 17 texts in English, Thai and Chinese. Thai is highest on every text except The cat drinks milk, where all three take 9.">
</picture>

*Source: this project's counts in [results.csv](results.csv).*

Every count, including the older tokenizer and the Thai and Chinese texts, is in [results.csv](results.csv). `make_charts.py` draws the charts in this section from it.

### What it means for cost

Input cost of sending the whole test set 1 million times in short requests, not counting message overhead:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/cost-dark.svg">
  <img src="charts/cost-light.svg" alt="Bar chart of input cost for English, Thai and Chinese. Fable 5.2: $1,096, $2,272, $1,104. Opus 5.6: $548, $1,136, $552. Sonnet 5.6: $274, $568, $276. Haiku 5.5: $14, $28, $14. Opus 4.6: $465, $1,420, $690. Haiku 4.5: $93, $284, $138.">
</picture>

*Source: this project's counts in [results.csv](results.csv), multiplied by Anthropic's prices [[1]](#ref-1).*

On current models, Thai costs about twice as much as English for the same content, and Chinese costs about the same.

Moving from Opus 4.6 to Opus 5.6 cuts the price per token by 20%. Thai and Chinese get that full saving, because their token counts didn't change. These short English texts cost about 18% more, because the extra tokens outweigh the lower price.

### What it means for context

How many copies of the test set fit in a full context window, not counting message overhead or a reply:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/context-dark.svg">
  <img src="charts/context-light.svg" alt="Bar chart of copies that fit, for English, Thai and Chinese. 1M tokens on current models: 7,299, 3,521, 7,246. 1M tokens on Opus 4.6: 10,752, 3,521, 7,246. 200K tokens on Haiku 4.5: 2,150, 704, 1,449.">
</picture>

*Source: this project's counts in [results.csv](results.csv) and Anthropic's context window sizes [[2]](#ref-2).*

If these ratios hold for longer text, a conversation held entirely in Thai would reach the limit about twice as fast on current models as the same one in English. Because history is sent again each turn, it would also cost about twice as much throughout.

### Limits

- The test set is 17 short texts. Longer or more specialised writing may give different ratios.
- The translations were written by Claude and have not been checked by native speakers.
- Counts are approximate, because message overhead is estimated.
- Token counts say nothing about how well a model answers in each language. Testing that would mean asking the same questions about matching documents in each language, at several lengths.

## Language Cost Meter

An interactive page that turns these counts into something you can explore. This is a first version.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="meter/screenshot-dark.png">
  <img src="meter/screenshot-light.png" alt="The Language Cost Meter showing You like coffee. on Opus 5.6, split into token blocks: English 6 tokens, Thai 12 and Chinese 10, with the cost of sending each one a million times.">
</picture>

- **See the splits:** pick one of the 17 texts and one of the six models to see each language broken into token blocks, with its token count and cost.
- **See the effect on long documents:** drag a slider to see how much of the context window each language fills, and what it costs to send.
- **Count your own text:** paste the same text in up to three languages to get live counts from Claude's token counting endpoint.

**Price tiers can widen the gap.** Haiku 5.5 charges five times the rate for the whole request once a prompt passes 100,000 tokens [[1]](#ref-1). A document of 59,000 tokens in English would be about 122,000 in Thai, so only the Thai version pays the higher rate and costs about 10 times as much, not twice. This is calculated from the average ratio of the 17 short texts, not measured on a real document.

### Run the meter

To look around with the saved counts, download the project and open `meter/index.html` in a browser.

To count your own text, install `requirements.txt`, set up Claude API credentials, then run:

```
python meter/server.py
```

Open `http://localhost:8765`. Counting is free. The server only accepts connections from your own computer, and sends the text you paste to Claude's API.

### Limits of the meter

- **Splits are estimates.** The API returns only totals, so boundaries are worked out as described [above](#example-one-sentence-on-two-models). Where they can't be separated, the meter shows one block with several bars. It keeps "offee" as one two-token block for this reason, while the picture above shows the less certain "off" and "ee". Your own text gets counts only, not splits.
- **The long-document part is calculated.** It assumes a long document keeps the average ratio of the 17 short texts. Real documents may differ.
- **Costs are for input only.** They leave out the model's reply, message overhead and prompt caching. Prices and context window sizes were checked on 30 December 2026 and can change.
- **Only Claude models and three languages** are covered.
- **It doesn't measure quality.** It shows what text costs, not how well a model answers in each language.
- **Native speakers have not checked the translations.**

## References

Years are when each paper first appeared online. Where a paper was later published, the venue follows the title. Web pages were checked on 27 December 2026.

1. <a id="ref-1"></a>Anthropic (2026). *Pricing*. Claude API documentation. [platform.claude.com/docs/en/about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing)
2. <a id="ref-2"></a>Anthropic (2026). *Models overview*. Claude API documentation. [platform.claude.com/docs/en/models/overview](https://platform.claude.com/docs/en/models/overview)
3. <a id="ref-3"></a>Anthropic (2026). *Context windows*. Claude API documentation. [platform.claude.com/docs/en/build-with-claude/context-windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)
4. <a id="ref-4"></a>Hong, K., Troynikov, A., & Huber, J. (2025). *Context Rot: How Increasing Input Tokens Impacts LLM Performance*. Chroma technical report. [research.trychroma.com/context-rot](https://research.trychroma.com/context-rot)
5. <a id="ref-5"></a>Wu, D., Wang, H., Yu, W., et al. (2024). *LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory*. ICLR 2025. [arxiv.org/abs/2410.10813](https://arxiv.org/abs/2410.10813)
6. <a id="ref-6"></a>Liu, N. F., Lin, K., Hewitt, J., et al. (2023). *Lost in the Middle: How Language Models Use Long Contexts*. TACL. [arxiv.org/abs/2307.03172](https://arxiv.org/abs/2307.03172)
7. <a id="ref-7"></a>Kim, Y., Russell, J., Karpinska, M., & Iyyer, M. (2025). *One ruler to measure them all: Benchmarking multilingual long-context language models* (OneRuler). arXiv. [arxiv.org/abs/2503.01996](https://arxiv.org/abs/2503.01996)
8. <a id="ref-8"></a>Agrawal, A., Dang, A., Nezhad, S. B., et al. (2024). *Evaluating Multilingual Long-Context Models for Retrieval and Reasoning*. MRL 2024. [arxiv.org/abs/2409.18006](https://arxiv.org/abs/2409.18006)
9. <a id="ref-9"></a>Anthropic (2026). *Prompting best practices*. Claude API documentation. [platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
10. <a id="ref-10"></a>Jiang, H., Wu, Q., Luo, X., et al. (2023). *LongLLMLingua: Accelerating and Enhancing LLMs in Long Context Scenarios via Prompt Compression*. ACL 2024. [arxiv.org/abs/2310.06839](https://arxiv.org/abs/2310.06839)
11. <a id="ref-11"></a>Microsoft Research (2023). *LLMLingua: Innovating LLM efficiency with prompt compression*. Blog post. [www.microsoft.com/en-us/research/blog/llmlingua-innovating-llm-efficiency-with-prompt-compression](https://www.microsoft.com/en-us/research/blog/llmlingua-innovating-llm-efficiency-with-prompt-compression/)
12. <a id="ref-12"></a>Salle, J., Bhatnagar, H., Bethge, M., et al. (2026). *Benchmarks Are Surprisingly Compaction-Friendly*. arXiv. [arxiv.org/abs/2610.31778](https://arxiv.org/abs/2610.31778)
13. <a id="ref-13"></a>Wang, Z., Zhang, Y., Lee, D., et al. (2026). *Lost in Context Compaction: When LLM Systems Drop Side Constraints*. arXiv. [arxiv.org/abs/2608.11242](https://arxiv.org/abs/2608.11242)
14. <a id="ref-14"></a>Chen, J., Chen, L., Chen, Y., et al. (2026). *CompAct-Bench: A Benchmark for Working-Context Compaction in Long-Horizon Agent Tasks*. arXiv. [arxiv.org/abs/2611.25673](https://arxiv.org/abs/2611.25673)
15. <a id="ref-15"></a>Petrov, A., La Malfa, E., Torr, P. H. S., & Bibi, A. (2023). *Language Model Tokenizers Introduce Unfairness Between Languages*. NeurIPS 2023. [arxiv.org/abs/2305.15425](https://arxiv.org/abs/2305.15425)
16. <a id="ref-16"></a>Ahia, O., Kumar, S., Gonen, H., et al. (2023). *Do All Languages Cost the Same? Tokenization in the Era of Commercial Language Models*. EMNLP 2023, 9904–9923. [aclanthology.org/2023.emnlp-main.614](https://aclanthology.org/2023.emnlp-main.614/)
17. <a id="ref-17"></a>Lundin, J. M., Zhang, A., Karim, N., et al. (2025). *The Token Tax: Systematic Bias in Multilingual Tokenization*. AfricaNLP 2026. [arxiv.org/abs/2509.05486](https://arxiv.org/abs/2509.05486)
18. <a id="ref-18"></a>Pipatanakul, K., Jirabovonvisut, P., Manakul, P., et al. (2023). *Typhoon: Thai Large Language Models*. arXiv. [arxiv.org/abs/2312.13951](https://arxiv.org/abs/2312.13951)
19. <a id="ref-19"></a>Si, C., Zhang, Z., Chen, Y., et al. (2021). *Sub-Character Tokenization for Chinese Pretrained Language Models*. TACL. [arxiv.org/abs/2106.00400](https://arxiv.org/abs/2106.00400)
20. <a id="ref-20"></a>Common Crawl (2026). *Crawl statistics: languages*, crawl CC-MAIN-2026-51. [commoncrawl.github.io/cc-crawl-statistics/plots/languages](https://commoncrawl.github.io/cc-crawl-statistics/plots/languages)
21. <a id="ref-21"></a>Touvron, H., Martin, L., Stone, K., et al. (2023). *Llama 2: Open Foundation and Fine-Tuned Chat Models*. arXiv. [arxiv.org/abs/2307.09288](https://arxiv.org/abs/2307.09288)
22. <a id="ref-22"></a>Kargaran, A. H., Modarressi, A., Nikeghbal, N., et al. (2024). *MEXA: Multilingual Evaluation of English-Centric LLMs via Cross-Lingual Alignment*. ACL Findings 2025. [arxiv.org/abs/2410.05873](https://arxiv.org/abs/2410.05873)
23. <a id="ref-23"></a>Penedo, G., Kydlíček, H., Ben allal, L., et al. (2024). *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale*. NeurIPS 2024 Datasets and Benchmarks. Amounts are from the dataset page. [huggingface.co/datasets/HuggingFaceFW/fineweb](https://huggingface.co/datasets/HuggingFaceFW/fineweb)
24. <a id="ref-24"></a>Penedo, G., Kydlíček, H., Sabolčec, V., et al. (2025). *FineWeb2: One Pipeline to Scale Them All*. arXiv:2506.20920. Amounts are from the dataset page. [huggingface.co/datasets/HuggingFaceFW/fineweb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2)
25. <a id="ref-25"></a>Besiroglu, T., Erdil, E., Barnett, M., & You, J. (2024). *Chinchilla Scaling: A replication attempt*. arXiv. [arxiv.org/abs/2404.10102](https://arxiv.org/abs/2404.10102)
26. <a id="ref-26"></a>Hoffmann, J., Borgeaud, S., Mensch, A., et al. (2022). *Training Compute-Optimal Large Language Models* (Chinchilla). arXiv. [arxiv.org/abs/2203.15556](https://arxiv.org/abs/2203.15556)
27. <a id="ref-27"></a>Longpre, S., Kudugunta, S., Muennighoff, N., et al. (2025). *ATLAS: Adaptive Transfer Scaling Laws for Multilingual Pretraining, Finetuning, and Decoding the Curse of Multilinguality*. ICLR 2026. [arxiv.org/abs/2510.22037](https://arxiv.org/abs/2510.22037)
28. <a id="ref-28"></a>Anthropic (2026). *Token counting*. Claude API documentation. [platform.claude.com/docs/en/build-with-claude/token-counting](https://platform.claude.com/docs/en/build-with-claude/token-counting)
