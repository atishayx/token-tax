# Same question, different language: how many tokens does AI use?

AI models don't read words. They read **tokens**, and API costs, context-window limits and response speed all depend on how many tokens your text becomes.

This project takes **10 everyday questions** (health insurance, income tax, train waitlist, UPI, passport, electricity bill and more), writes each one in **English, Hinglish, Hindi and Tamil**, and counts the tokens across **5 tokenizers**.

![Token count chart](token_chart.png)

## Results

Total tokens for the 10 questions (ratio vs English in brackets):

| Tokenizer | English | Hinglish | Hindi | Tamil |
|---|---|---|---|---|
| GPT-4 (cl100k) | 143 | 205 (1.4x) | 625 (4.4x) | 1015 (7.1x) |
| GPT-4o (o200k) | 141 | 189 (1.3x) | 206 (1.5x) | 261 (1.9x) |
| Qwen3 | 145 | 207 (1.4x) | 582 (4.0x) | 825 (5.7x) |
| Mistral 7B | 148 | 226 (1.5x) | 659 (4.5x) | 849 (5.7x) |
| Sarvam-1 (Indian) | 155 | 262 (1.7x) | 177 (1.1x) | 172 (1.1x) |

Tokens for a single word:

| Tokenizer | health | स्वास्थ्य | ஆரோக்கியம் |
|---|---|---|---|
| GPT-4 (cl100k) | 1 | 9 | 15 |
| GPT-4o (o200k) | 1 | 2 | 4 |
| Qwen3 | 1 | 9 | 11 |
| Mistral 7B | 1 | 10 | 15 |
| Sarvam-1 (Indian) | 1 | 1 | 2 |

## What stands out

- **The tokenizer matters more than the language.** The same Tamil text is 1,015 tokens on GPT-4's tokenizer and 172 on Sarvam-1's.
- **Newer tokenizers are much better at Indian languages.** GPT-4o's tokenizer uses 67% fewer tokens on the Hindi questions than GPT-4's.
- **Hinglish is not a free shortcut.** It costs 1.3–1.7x English on every tokenizer, and on Sarvam-1, Hindi in Devanagari is cheaper than Hinglish.

## Run it yourself

```
pip install tiktoken transformers sentencepiece protobuf matplotlib
python token_cost_test.py
```

No GPU or API key is needed: only tokenizer files are downloaded. Llama and Gemma are gated on Hugging Face. To include them, accept their licenses and log in with `hf auth login`.

The script prints the tables, saves `token_chart.png`, `token_results_summary.csv` and `token_results_by_sentence.csv`.

To test another language, add a list of the same 10 sentences to `SENTENCES` and its name to `LANGUAGES` in the script.

## Limitations

- 10 sentences is a small sample. The direction is clear, but exact ratios will shift with different text.
- This measures token count only, not answer quality. A model that uses fewer tokens is not automatically better at answering in that language.