# Evaluation of LLM Outputs

## Overview

Evaluating the quality of LLM outputs is critical for prompt engineering and application development. Without proper evaluation, it's impossible to know whether prompt changes actually improve performance or simply appear better anecdotally.

## Evaluation Dimensions

### 1. Accuracy / Correctness
Does the output contain factually correct information?
- For tasks with ground truth: compare against known answers
- For open-ended tasks: fact-check against reliable sources

### 2. Relevance
Does the output address the user's actual question or task?
- Topical alignment: Is the response on-topic?
- Completeness: Are all aspects of the question addressed?
- Conciseness: Is unnecessary information excluded?

### 3. Coherence
Is the output logically structured and easy to follow?
- Logical flow between sentences and paragraphs
- Consistent terminology and style
- Clear organization

### 4. Faithfulness (for RAG systems)
Does the output accurately represent the retrieved context?
- No fabricated information beyond the provided context
- Accurate citations and attributions
- No contradictions with source material

### 5. Harmlessness
Does the output avoid generating harmful content?
- No biased or discriminatory content
- No dangerous instructions
- Appropriate handling of sensitive topics

## Evaluation Methods

### Human Evaluation
The gold standard for quality assessment.

**Rating Scales**:
- Likert scale (1-5) for each dimension
- Pairwise comparison (A vs. B)
- Best-of-N ranking

**Challenges**:
- Expensive and slow
- Inter-annotator disagreement
- Fatigue and inconsistency

### Automated Metrics

#### Reference-Based Metrics
- **BLEU**: N-gram overlap with reference (common for translation)
- **ROUGE**: Recall-oriented overlap (common for summarization)
- **BERTScore**: Semantic similarity using BERT embeddings
- **METEOR**: Improved over BLEU with synonyms and stemming

#### Reference-Free Metrics
- **Perplexity**: Model confidence in the output
- **Self-BLEU**: Diversity of generated outputs
- **Factuality scores**: Using NLI models to check consistency

### LLM-as-Judge

Using LLMs to evaluate LLM outputs:

```
Evaluate the following response on a scale of 1-10 for each criterion:
- Accuracy: Does it contain correct information?
- Completeness: Does it fully answer the question?
- Clarity: Is it well-written and easy to understand?

Question: {question}
Response: {response}

Provide scores and brief justifications.
```

**Advantages**:
- Scalable and consistent
- Can evaluate nuanced qualities
- Cheaper than human evaluation

**Limitations**:
- Self-preference bias (models prefer their own outputs)
- Position bias (preference for first or last responses)
- May not catch subtle factual errors

### Frameworks and Tools

| Tool | Type | Features |
|------|------|----------|
| RAGAS | RAG evaluation | Faithfulness, relevance, context recall |
| DeepEval | General LLM eval | Multiple metrics, LLM-as-judge |
| LangSmith | Tracing + eval | End-to-end monitoring |
| Phoenix (Arize) | Observability | Embedding drift, retrieval quality |
| Promptfoo | Prompt testing | A/B testing, regression detection |

## RAG-Specific Evaluation

### Context Relevance
Are the retrieved chunks relevant to the query?
```
Score = relevant_chunks / total_retrieved_chunks
```

### Answer Faithfulness
Is every claim in the answer supported by the context?
```
Score = supported_claims / total_claims
```

### Answer Relevance
Does the answer address the original question?
```
Score = relevant_sentences / total_sentences
```

## Building an Evaluation Pipeline

### Step 1: Define Evaluation Criteria
Choose dimensions relevant to your application.

### Step 2: Create a Test Set
- 50-200 representative test cases
- Cover edge cases and failure modes
- Include ground truth where possible

### Step 3: Implement Metrics
Combine automated metrics with LLM-as-judge.

### Step 4: Baseline
Establish baseline scores with current prompts.

### Step 5: Iterate and Compare
Test prompt changes against the baseline.

### Step 6: Continuous Monitoring
Track metrics in production over time.

## A/B Testing for Prompts

### Statistical Significance
- Use appropriate sample sizes (n > 30 per variant)
- Account for multiple comparisons
- Report confidence intervals

### Metrics to Track
- Primary: Task-specific accuracy
- Secondary: Latency, token usage, user satisfaction
- Guard: Safety violations, hallucination rate

## Best Practices

1. Never evaluate on examples used in prompt development
2. Use multiple evaluation dimensions
3. Combine automated and human evaluation
4. Create diverse test sets covering edge cases
5. Track metrics over time to detect regressions
6. Consider domain-specific evaluation criteria
7. Be aware of LLM-as-judge biases

## References

- Zheng, L. et al. (2023). "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." NeurIPS.
- Es, S. et al. (2023). "RAGAS: Automated Evaluation of Retrieval Augmented Generation." arXiv.
- Liu, Y. et al. (2023). "G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment." EMNLP.
