# Self-Consistency Prompting

## Definition

Self-consistency is an advanced prompting strategy introduced by Wang et al. (2023) that improves upon chain-of-thought prompting by sampling multiple reasoning paths and selecting the most consistent answer through majority voting. Instead of relying on a single greedy decoding path, self-consistency leverages the intuition that complex problems often admit multiple valid reasoning approaches that converge on the correct answer.

## Core Mechanism

The self-consistency approach works in three steps:

1. **Sample Multiple Reasoning Paths**: Use the same CoT prompt but sample multiple outputs with temperature > 0
2. **Extract Final Answers**: Parse the final answer from each reasoning path
3. **Majority Vote**: Select the answer that appears most frequently across all samples

### Example

Given a math problem, sample 5 reasoning paths:
- Path 1: ... → Answer: 42
- Path 2: ... → Answer: 42
- Path 3: ... → Answer: 38
- Path 4: ... → Answer: 42
- Path 5: ... → Answer: 38

Majority vote: **42** (3 out of 5)

## Why Self-Consistency Works

### Diversity of Reasoning
Different reasoning paths may approach a problem from different angles. Correct answers tend to be reached by multiple valid reasoning chains, while incorrect answers typically arise from specific errors in a single chain.

### Error Reduction
Random errors in individual reasoning chains are unlikely to consistently produce the same wrong answer. By aggregating multiple samples, random errors are filtered out.

### Confidence Estimation
The degree of agreement among samples serves as a natural confidence measure. High agreement suggests the answer is likely correct, while low agreement indicates uncertainty.

## Performance Results

Wang et al. (2023) demonstrated significant improvements:
- **GSM8K**: 56.5% (CoT) → 74.4% (Self-consistency with 40 samples)
- **SVAMP**: 79.0% → 86.6%
- **AQuA**: 35.8% → 48.3%
- **CommonsenseQA**: 78.8% → 82.5%

## Implementation Considerations

### Number of Samples
- **5 samples**: Minimal improvement, good for cost-sensitive applications
- **10-20 samples**: Good balance of accuracy and cost
- **40+ samples**: Near-optimal performance, diminishing returns

### Temperature Setting
- Temperature of 0.5-0.7 provides good diversity without too much randomness
- Too low temperature (< 0.3) produces near-identical samples
- Too high temperature (> 1.0) introduces too much noise

### Answer Extraction
Robust answer extraction is crucial. Common approaches:
- Pattern matching for numerical answers
- Keyword extraction for classification
- Structured output parsing

## Advanced Variations

### Weighted Self-Consistency
Instead of simple majority voting, weight each reasoning path by its likelihood or coherence score.

### Universal Self-Consistency (USC)
For open-ended tasks where majority voting is not straightforward, use an LLM to determine consistency among sampled responses.

### Self-Consistency with Diverse Prompts
Sample reasoning paths from slightly different prompts or with different few-shot examples to increase diversity.

## Cost-Performance Trade-offs

The main drawback of self-consistency is increased API cost:
- k samples = k× the cost of a single query
- For production systems, consider adaptive sampling: start with fewer samples and add more if agreement is low

## Practical Tips

1. Start with 5-10 samples to assess improvement
2. Use temperature 0.5-0.7 for good diversity
3. Implement robust answer parsing
4. Monitor agreement levels as a confidence indicator
5. Consider cost budgets when choosing sample count
6. Combine with few-shot CoT for best results

## When to Use Self-Consistency

- Math and arithmetic reasoning tasks
- Tasks with verifiable correct answers
- When accuracy is more important than latency
- When the cost of errors outweighs the cost of multiple samples
- Classification tasks with clear categories

## Limitations

1. Significantly higher computational and API costs
2. Increased latency due to multiple model calls
3. Not effective for creative or open-ended tasks
4. Requires robust answer extraction logic
5. Diminishing returns with very large sample counts

## References

- Wang, X. et al. (2023). "Self-Consistency Improves Chain of Thought Reasoning in Language Models." ICLR.
- Aggarwal, P. et al. (2023). "Let's Sample Step by Step: Adaptive-Consistency for Efficient Reasoning with LLMs."
- Chen, X. et al. (2023). "Universal Self-Consistency for Large Language Model Generation." arXiv.
