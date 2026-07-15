# Temperature and Sampling Strategies

## Overview

Temperature and sampling parameters control the randomness and creativity of LLM outputs. Understanding these parameters is essential for prompt engineering, as they significantly affect output quality, consistency, and diversity.

## Temperature

### Definition
Temperature (T) is a scaling factor applied to the logits (raw output scores) before the softmax function converts them to probabilities. It controls the "sharpness" of the probability distribution.

### Mathematical Formulation
```
P(token_i) = exp(logit_i / T) / Σ exp(logit_j / T)
```

### Temperature Effects
- **T = 0**: Deterministic (greedy decoding) — always picks the highest probability token
- **T = 0.1-0.3**: Very focused, almost deterministic with slight variation
- **T = 0.5-0.7**: Balanced — good mix of quality and variety
- **T = 0.8-1.0**: More creative and diverse outputs
- **T = 1.2-2.0**: Highly random, may produce incoherent text

### Recommended Temperature Settings by Task

| Task Type | Temperature | Reasoning |
|-----------|-------------|-----------|
| Factual Q&A | 0.0-0.2 | Accuracy is paramount |
| Code generation | 0.0-0.3 | Syntax correctness required |
| Classification | 0.0 | Deterministic output needed |
| Summarization | 0.3-0.5 | Balance accuracy and fluency |
| Creative writing | 0.7-1.0 | Diversity and originality valued |
| Brainstorming | 0.8-1.2 | Maximum creativity desired |
| Dialogue/Chat | 0.5-0.7 | Natural but coherent |

## Top-p (Nucleus Sampling)

### Definition
Top-p sampling selects from the smallest set of tokens whose cumulative probability exceeds the threshold p. This dynamically adjusts the number of candidate tokens based on the distribution.

### How It Works
1. Sort tokens by probability (descending)
2. Accumulate probabilities until sum ≥ p
3. Sample from this subset (renormalized)

### Example
If p = 0.9 and the top tokens have probabilities:
- "the" (0.4), "a" (0.25), "an" (0.15), "this" (0.1), "that" (0.05)...
- Nucleus includes: "the", "a", "an" (cumulative = 0.8)
- Add "this" (cumulative = 0.9) ✓
- Sample from {"the", "a", "an", "this"}

### Recommended Top-p Values
- **p = 0.1-0.3**: Very conservative, near-deterministic
- **p = 0.5-0.7**: Moderate diversity
- **p = 0.9**: Standard setting (OpenAI default)
- **p = 0.95-1.0**: Maximum diversity

## Top-k Sampling

### Definition
Top-k sampling restricts the model to only consider the k most probable next tokens. Unlike top-p, the number of candidates is fixed regardless of the probability distribution.

### Key Difference from Top-p
- **Top-k = 50**: Always considers exactly 50 tokens
- **Top-p = 0.9**: May consider 3 tokens or 300, depending on the distribution

Top-p is generally preferred because it adapts to the confidence of the model at each step.

## Temperature + Top-p Interaction

### General Guidelines
- Use temperature OR top-p, not both with extreme values
- If using both, keep one close to default
- OpenAI recommends: "We generally recommend altering temperature or top_p but not both"

### Common Combinations
| Use Case | Temperature | Top-p |
|----------|-------------|-------|
| Precise extraction | 0.0 | 1.0 |
| Standard chat | 0.7 | 0.9 |
| Creative writing | 1.0 | 0.95 |
| Code completion | 0.2 | 0.1 |

## Other Sampling Parameters

### Frequency Penalty
Reduces repetition by penalizing tokens based on how frequently they appear in the output so far.
- Range: -2.0 to 2.0
- Higher values = less repetition
- Useful for: Preventing the model from getting stuck in loops

### Presence Penalty
Penalizes tokens that have appeared at all in the output, regardless of frequency.
- Range: -2.0 to 2.0
- Higher values = more topic diversity
- Useful for: Encouraging the model to explore new topics

### Repetition Penalty
Similar to frequency penalty but applied differently by some model providers.

### Max Tokens
Limits the length of the generated response.
- Set based on expected output length
- Leave some buffer for the model to complete thoughts
- Too low may cause truncated responses

## Practical Tips

1. **Start with defaults** and adjust incrementally
2. **Log temperature settings** alongside outputs for reproducibility
3. **Use T=0 for evaluation** to get deterministic results
4. **Increase temperature** if outputs are too generic or repetitive
5. **Decrease temperature** if outputs are incoherent or off-topic
6. **For production systems**, test multiple temperature values on your evaluation set
7. **Self-consistency benefits** from higher temperatures (T=0.5-0.7 for diverse samples)

## Common Pitfalls

1. Using high temperature for factual tasks → hallucinations
2. Using T=0 for creative tasks → boring, generic outputs
3. Setting both temperature and top-p to extreme values → unpredictable behavior
4. Forgetting to set temperature for reproducible experiments
5. Not considering the interaction between temperature and prompt design

## References

- Holtzman, A. et al. (2020). "The Curious Case of Neural Text Degeneration." ICLR.
- OpenAI. (2024). "API Reference: Chat Completions."
- Anthropic. (2024). "API Reference: Messages."
- Fan, A. et al. (2018). "Hierarchical Neural Story Generation." ACL.
