# Week 4 – Task 3: Transformer Concepts

1. **Encoder-only models:** BERT reads text bidirectionally and is useful for classification, sentiment analysis and understanding text.
2. **Decoder-only models:** GPT-2 predicts the next token using previous tokens and is useful for text generation.
3. **Self-attention:** Transformers calculate relationships between tokens using Query, Key and Value vectors.
4. **Multi-head attention:** Multiple attention heads learn different relationships and their outputs are concatenated and projected.
5. **Positional encoding:** Sinusoidal values provide information about token positions because attention alone does not represent word order.
6. **Why Transformers replaced RNNs in many NLP tasks:** They process tokens in parallel during training and capture long-range relationships more effectively, while RNNs process sequences step by step.