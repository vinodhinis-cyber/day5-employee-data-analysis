import matplotlib.pyplot as plt
import numpy as np
from transformers import pipeline

np.random.seed(0)


# PART 1: SINGLE-HEAD SELF-ATTENTION

print("=" * 60)
print("PART 1: SINGLE-HEAD SELF-ATTENTION")
print("=" * 60)

tokens = np.random.rand(4, 4)

Wq = np.random.rand(4, 4)
Wk = np.random.rand(4, 4)
Wv = np.random.rand(4, 4)

Q = tokens @ Wq
K = tokens @ Wk
V = tokens @ Wv

d = Q.shape[1]

scores = Q @ K.T / np.sqrt(d)

exp_scores = np.exp(scores - np.max(scores, axis=1, keepdims=True))
attention_weights = exp_scores / np.sum(exp_scores, axis=1, keepdims=True)

attention_output = attention_weights @ V

print("\nAttention weights (4x4):")
print(attention_weights)

print("\nSum of each attention row:")
print(attention_weights.sum(axis=1))

print("\nAttention output:")
print(attention_output)

assert np.allclose(attention_weights.sum(axis=1), 1.0)


# PART 2: TWO-HEAD MULTI-HEAD ATTENTION

print("\n" + "=" * 60)
print("PART 2: TWO-HEAD MULTI-HEAD ATTENTION")
print("=" * 60)

num_heads = 2
head_dim = 2
d_model = 4

Wq_multi = np.random.rand(d_model, d_model)
Wk_multi = np.random.rand(d_model, d_model)
Wv_multi = np.random.rand(d_model, d_model)

Q_multi = tokens @ Wq_multi
K_multi = tokens @ Wk_multi
V_multi = tokens @ Wv_multi

# Split each projection into two heads
Q_heads = Q_multi.reshape(4, num_heads, head_dim)
K_heads = K_multi.reshape(4, num_heads, head_dim)
V_heads = V_multi.reshape(4, num_heads, head_dim)

head_outputs = []

for head in range(num_heads):
    Q_h = Q_heads[:, head, :]
    K_h = K_heads[:, head, :]
    V_h = V_heads[:, head, :]

    head_scores = Q_h @ K_h.T / np.sqrt(head_dim)

    head_exp = np.exp(head_scores - np.max(head_scores, axis=1, keepdims=True))
    head_weights = head_exp / np.sum(head_exp, axis=1, keepdims=True)

    head_output = head_weights @ V_h
    head_outputs.append(head_output)

    print(f"\nHead {head + 1} attention weights:")
    print(head_weights)

    print(f"Head {head + 1} row sums:")
    print(head_weights.sum(axis=1))

    assert np.allclose(head_weights.sum(axis=1), 1.0)

# Concatenate both head outputs
concatenated = np.concatenate(head_outputs, axis=1)

# Apply output projection
W_output = np.random.rand(d_model, d_model)
multi_head_output = concatenated @ W_output

print("\nConcatenated head output:")
print(concatenated)

print("\nOutput projection:")
print(W_output)

print("\nFinal multi-head attention output:")
print(multi_head_output)


# PART 3: SINUSOIDAL POSITIONAL ENCODING

print("\n" + "=" * 60)
print("PART 3: SINUSOIDAL POSITIONAL ENCODING")
print("=" * 60)

positions = 10
dimensions = 8

positional_encoding = np.zeros((positions, dimensions))

for pos in range(positions):
    for i in range(dimensions):
        angle = pos / (10000 ** ((2 * (i // 2)) / dimensions))

        if i % 2 == 0:
            positional_encoding[pos, i] = np.sin(angle)
        else:
            positional_encoding[pos, i] = np.cos(angle)

print("\nPositional encoding (10 x 8):")
print(positional_encoding)

plt.figure(figsize=(9, 5))
plt.imshow(positional_encoding, cmap="viridis", aspect="auto")
plt.colorbar(label="Encoding Value")
plt.xlabel("Encoding Dimension")
plt.ylabel("Token Position")
plt.title("Sinusoidal Positional Encoding")
plt.xticks(range(dimensions))
plt.yticks(range(positions))
plt.tight_layout()
plt.savefig("positional_encoding_heatmap.png", dpi=300)
plt.close()

print("\nSaved positional_encoding_heatmap.png")


# PART 4: HUGGING FACE BERT FILL-MASK

print("\n" + "=" * 60)
print("PART 4: BERT FILL-MASK")
print("=" * 60)

fill_mask = pipeline("fill-mask", model="google-bert/bert-base-uncased")

bert_result = fill_mask("The capital of France is [MASK].")

for result in bert_result[:3]:
    print(result["sequence"], "Score:", result["score"])


# PART 5: HUGGING FACE GPT-2 TEXT GENERATION

print("\n" + "=" * 60)
print("PART 5: GPT-2 TEXT GENERATION")
print("=" * 60)

generator = pipeline("text-generation", model="openai-community/gpt2")

gpt_result = generator(
    "Artificial intelligence can help people",
    max_new_tokens=30,
    num_return_sequences=1,
    pad_token_id=50256,
)

print(gpt_result[0]["generated_text"])


print("\nALL TRANSFORMER CONCEPT TESTS COMPLETED.")
