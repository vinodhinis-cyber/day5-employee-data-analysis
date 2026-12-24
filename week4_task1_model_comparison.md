@'
# Week 4 - Task 1: Models, Tokens and Cost

## 1. Model Comparison

| Model family | Owner | Example model | Weights | Context window | Main strengths |
|---|---|---|---|---:|---|
| GPT | OpenAI | GPT-6.3 | Closed | 1,050,000 | Reasoning, coding, function calling and structured outputs |
| Claude | Anthropic | Claude Opus 5.6 | Closed | 1,000,000 | Coding, knowledge work and long-context processing |
| Llama | Meta | Llama 4 Scout | Open-weight | 10,000,000 | Multimodal understanding, coding and self-hosting |
| Gemini | Google | Gemini 3.8 Flash | Closed | 1,048,576 | Multimodal input, coding and function calling |

Note: Context windows refer to the specific example models. Llama is open-weight under Meta's license; this does not mean unrestricted use.

## 2. Model Recommendations

### Public Customer-Support Chatbot

- Recommended model: GPT-6.3.
- It offers advanced reasoning and instruction following.
- It supports function calling and structured outputs.
- It can answer customer questions and automate support workflows.
- A hosted API reduces the need to manage model infrastructure.

### Private On-Premise Tool

- Recommended model: Llama 4 Scout.
- Its weights are available for self-hosted deployment.
- On-premise hosting provides greater control over organizational data.
- Its multimodal capabilities support text and image inputs.
- Hardware requirements and Meta's license terms must be reviewed before deployment.

## 3. Token Counting Results

Tokenizer: cl100k_base

| Text type | Words | Tokens | Words per token |
|---|---:|---:|---:|
| Sentence | 13 | 14 | 0.929 |
| Paragraph | 46 | 63 | 0.730 |
| Page | 363 | 497 | 0.730 |
| JSON | 19 | 65 | 0.292 |
| Tamil Sentence | 6 | 79 | 0.076 |

## 4. Monthly Chatbot Cost Estimation

Assumptions:

- Chats per day: 1,000
- Days per month: 30
- Input tokens per chat: 1,500
- Output tokens per chat: 400
- Illustrative input price: $0.50 per million tokens
- Illustrative output price: $1.50 per million tokens

Calculations:

Monthly input tokens = 1,000 x 30 x 1,500 = 45,000,000

Monthly output tokens = 1,000 x 30 x 400 = 12,000,000

Input cost = (45,000,000 / 1,000,000) x $0.50 = $22.50

Output cost = (12,000,000 / 1,000,000) x $1.50 = $18.00

**Total estimated monthly cost = $40.50**

Note: These prices are illustrative assessment values, not actual API prices.

## 5. Context Window Comparison

| Text type | Tokens | Fits 8K? | Fits 128K? |
|---|---:|---|---|
| Sentence | 14 | Yes | Yes |
| Paragraph | 63 | Yes | Yes |
| Page | 497 | Yes | Yes |
| JSON | 65 | Yes | Yes |
| Tamil Sentence | 79 | Yes | Yes |

## 6. Bonus: Tokenizer Comparison

Tamil sample sentence: Same Tamil sample used in src/token_cost.py.

| Tokenizer | Token count |
|---|---:|
| cl100k_base | 91 |
| o200k_base | 20 |

## 7. Official References

1. OpenAI: https://developers.openai.com/api/docs/models
2. Anthropic: https://platform.claude.com/docs/en/models/overview
3. Meta Llama 4: https://ai.meta.com/blog/llama-4-multimodal-intelligence/
4. Google Gemini: https://docs.cloud.google.com/gemini/platform/models/gemini-3-8-flash
'@ | Set-Content -Path .\week4_task1_model_comparison.md -Encoding utf8
