# Chain-of-Thought (CoT) Prompting

## Definition

Chain-of-Thought (CoT) prompting is a technique that encourages large language models to generate intermediate reasoning steps before arriving at a final answer. Introduced by Wei et al. (2022), this approach significantly improves performance on complex reasoning tasks including arithmetic, commonsense reasoning, and symbolic manipulation.

## The Core Idea

Instead of asking the model to jump directly to an answer, CoT prompting guides the model to "think out loud," decomposing complex problems into sequential reasoning steps.

### Without CoT
```
Q: Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls. How many tennis balls does he have now?
A: 11
```

### With CoT
```
Q: Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls. How many tennis balls does he have now?
A: Roger started with 5 balls. 2 cans of 3 tennis balls each is 2 × 3 = 6 tennis balls. 5 + 6 = 11. The answer is 11.
```

## Types of Chain-of-Thought Prompting

### 1. Manual CoT (Few-Shot CoT)
Provide hand-crafted examples with detailed reasoning chains:

```
Q: [Problem 1]
A: [Step-by-step reasoning for problem 1]. The answer is [X].

Q: [Problem 2]
A: [Step-by-step reasoning for problem 2]. The answer is [Y].

Q: [Actual problem]
A:
```

### 2. Zero-Shot CoT
Simply append "Let's think step by step" to the prompt:
```
Q: [Problem]
A: Let's think step by step.
```

This remarkably simple technique, discovered by Kojima et al. (2022), produces significant improvements without any examples.

### 3. Auto-CoT
Automatically generates reasoning chains by:
1. Clustering questions by similarity
2. Selecting representative questions from each cluster
3. Using zero-shot CoT to generate reasoning chains for these representatives
4. Using these auto-generated chains as few-shot examples

## Why CoT Works

Several theories explain CoT's effectiveness:

1. **Decomposition**: Breaking complex problems into simpler sub-problems
2. **Working Memory**: Providing the model with a "scratchpad" for intermediate results
3. **Error Localization**: Making it easier to identify and correct reasoning errors
4. **Faithful Reasoning**: Encouraging the model to follow logical steps rather than pattern matching

## Performance Improvements

Wei et al. (2022) showed dramatic improvements with CoT on benchmarks:
- **GSM8K** (math): 17.9% → 58.1% (PaLM 540B)
- **SVAMP** (math): 79.0% → 86.7%
- **CommonsenseQA**: 73.5% → 80.2%
- **StrategyQA**: 65.4% → 73.4%

## Important Findings

### Model Size Matters
CoT prompting shows emergent behavior — it primarily benefits large models (100B+ parameters). Smaller models often produce incoherent chains that don't improve performance.

### Task Complexity
CoT is most beneficial for tasks requiring multi-step reasoning. For simple tasks (single-step classification), it may not provide significant improvements and can even hurt performance.

### Chain Quality
The quality of reasoning chains in few-shot examples matters. Incorrect chains can mislead the model, while high-quality chains improve performance even further.

## Advanced Variations

### Least-to-Most Prompting
Decomposes problems from simple to complex:
1. First, break the problem into sub-problems
2. Solve each sub-problem sequentially
3. Use solutions from earlier sub-problems to solve later ones

### Complexity-Based CoT
Select few-shot examples with the most complex reasoning chains, as these tend to produce better results.

### Contrastive CoT
Include both correct and incorrect reasoning chains, explicitly showing what NOT to do.

## Practical Tips for CoT Prompting

1. Use CoT for tasks requiring multi-step reasoning
2. Keep reasoning chains clear and concise
3. For few-shot CoT, use 4-8 diverse examples
4. Verify the correctness of your example chains
5. Combine with self-consistency for better accuracy
6. Use "The answer is [X]" format to clearly delineate the final answer
7. For zero-shot CoT, "Let's think step by step" is the most effective trigger phrase

## Limitations

1. Increased token usage (longer prompts and responses)
2. Higher latency due to longer generation
3. May produce plausible but incorrect reasoning chains
4. Not effective for very simple tasks
5. Requires large models to be effective

## References

- Wei, J. et al. (2022). "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models." NeurIPS.
- Kojima, T. et al. (2022). "Large Language Models are Zero-Shot Reasoners." NeurIPS.
- Zhang, Z. et al. (2022). "Automatic Chain of Thought Prompting in Large Language Models." ICLR.
- Zhou, D. et al. (2022). "Least-to-Most Prompting Enables Complex Reasoning in Large Language Models." ICLR.
