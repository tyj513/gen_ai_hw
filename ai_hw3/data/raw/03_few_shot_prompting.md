# Few-Shot Prompting

## Definition

Few-shot prompting is a technique where a small number of examples (typically 2-8) are included in the prompt to demonstrate the desired task behavior. This helps the model understand the expected input-output pattern without any parameter updates.

## The In-Context Learning Paradigm

Few-shot prompting leverages a phenomenon called "in-context learning" (ICL), where LLMs learn to perform tasks by observing examples within the prompt. This was first prominently demonstrated in the GPT-3 paper by Brown et al. (2020).

### Example: Sentiment Classification

```
Classify the sentiment of each review.

Review: "This movie was absolutely fantastic, I loved every minute!"
Sentiment: Positive

Review: "The plot was confusing and the acting was wooden."
Sentiment: Negative

Review: "It was okay, nothing special but not terrible either."
Sentiment: Neutral

Review: "The special effects were breathtaking but the story felt rushed."
Sentiment:
```

## Types of Few-Shot Prompting

### Standard Few-Shot
Provide input-output pairs that demonstrate the task.

### k-Shot Prompting
The "k" in k-shot refers to the number of examples:
- **1-shot**: One example (minimum viable demonstration)
- **3-shot**: Three examples (good balance of clarity and token efficiency)
- **5-shot**: Five examples (more robust pattern recognition)
- **8+ shot**: Many examples (diminishing returns, may hit token limits)

### Diverse Few-Shot
Include examples that cover different edge cases or categories to improve robustness.

### Stratified Few-Shot
When dealing with classification, include balanced examples from each class.

## Best Practices for Example Selection

### 1. Diversity of Examples
Choose examples that represent different aspects of the task:
- Different input lengths
- Different categories or classes
- Edge cases
- Both simple and complex instances

### 2. Example Quality
Each example should be:
- Correct and unambiguous
- Representative of the expected output
- Consistently formatted
- Clear in its demonstration of the task

### 3. Example Ordering
Research shows that the order of examples can significantly affect performance:
- Place the most relevant example last (closest to the query)
- Vary the order of categories to avoid bias
- For complex tasks, progress from simple to complex examples

### 4. Example Format Consistency
Maintain a consistent format across all examples:
```
Input: [text]
Output: [result]

Input: [text]
Output: [result]
```

## Impact of Example Selection on Performance

Liu et al. (2022) demonstrated that example selection significantly impacts few-shot performance. Key findings:
- Semantically similar examples to the test input improve performance
- Random example selection can lead to high variance in results
- Diverse example sets generally outperform homogeneous ones

## Dynamic Few-Shot Selection

Advanced implementations use dynamic example selection, where examples are retrieved based on similarity to the current query:

1. Maintain a database of high-quality input-output pairs
2. When a new query arrives, find the most similar examples
3. Include these as few-shot examples in the prompt

This approach, sometimes called "retrieval-augmented few-shot prompting," combines the benefits of RAG with few-shot learning.

## Limitations of Few-Shot Prompting

1. **Token Cost**: Examples consume valuable context window space
2. **Example Bias**: Poor example selection can introduce biases
3. **Scalability**: For complex tasks, finding good examples can be challenging
4. **Format Lock-in**: The model may over-fit to the exact format of examples

## When Few-Shot Outperforms Zero-Shot

- Tasks requiring specific output formats
- Domain-specific classification tasks
- Tasks with ambiguous instructions
- Mathematical reasoning problems
- Code generation in specific patterns
- Data transformation tasks

## Practical Implementation Tips

1. Start with 3 examples and adjust based on performance
2. Always include edge cases in your examples
3. Ensure examples are factually correct
4. Use consistent delimiters between examples
5. Consider dynamic example selection for production systems
6. Monitor token usage to optimize cost vs. quality

## References

- Brown, T. et al. (2020). "Language Models are Few-Shot Learners." NeurIPS.
- Liu, J. et al. (2022). "What Makes Good In-Context Examples for GPT-3?" ACL Workshop.
- Min, S. et al. (2022). "Rethinking the Role of Demonstrations: What Makes In-Context Learning Work?" EMNLP.
