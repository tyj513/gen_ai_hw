# Context Window Management

## Definition

The context window is the maximum number of tokens an LLM can process in a single request (input + output combined). Effective context window management is critical for prompt engineering, especially when working with long documents, multi-turn conversations, or complex RAG systems.

## Context Window Sizes (2024-2025)

| Model | Context Window | Approximate Pages |
|-------|---------------|-------------------|
| GPT-4o | 128K tokens | ~300 pages |
| Claude 3.5 Sonnet | 200K tokens | ~500 pages |
| Gemini 1.5 Pro | 1M tokens | ~2,500 pages |
| Llama 3.1 | 128K tokens | ~300 pages |
| Mistral Large | 128K tokens | ~300 pages |

## The "Lost in the Middle" Problem

Liu et al. (2023) discovered that LLMs have a U-shaped attention pattern:
- **High attention**: Beginning and end of the context
- **Low attention**: Middle of the context

This means information placed in the middle of a long prompt is more likely to be ignored or underweighted.

### Implications for Prompt Design
1. Place the most important information at the beginning or end
2. For RAG systems, put the most relevant chunks first and last
3. Keep critical instructions at the top of the system prompt
4. Repeat key instructions at the end as a reminder

## Context Window Optimization Strategies

### 1. Summarization-Based Compression
Summarize earlier parts of the conversation to fit within the window:
```
[Summary of turns 1-10]
[Full text of turns 11-15]
[Current query]
```

### 2. Sliding Window
Keep only the most recent N turns of conversation:
- Simple to implement
- May lose important early context
- Works well for task-focused conversations

### 3. Hierarchical Summarization
```
Level 1: Full recent context (last 3 turns)
Level 2: Summarized recent history (turns 4-10)
Level 3: Key facts extracted (turns 1-3)
```

### 4. Selective Context
Include only the most relevant parts of the conversation history based on the current query:
1. Embed all conversation turns
2. Find turns most relevant to current query
3. Include those turns (full text) + summarize the rest

### 5. Map-Reduce for Long Documents
For documents exceeding the context window:
1. **Map**: Process each chunk independently
2. **Reduce**: Combine chunk-level outputs into a final result

```
Chunk 1 → Summary 1
Chunk 2 → Summary 2     → Final Summary
Chunk 3 → Summary 3
Chunk 4 → Summary 4
```

## Token Counting and Budgeting

### Token Estimation
- English: ~4 characters per token, ~0.75 words per token
- Chinese/Japanese: ~1-2 characters per token
- Code: Variable (keywords compress well, variable names don't)

### Budget Allocation
For a 4096-token context window:
```
System prompt:     ~500 tokens (12%)
Conversation history: ~1500 tokens (37%)
Retrieved context:    ~1500 tokens (37%)
Query:               ~100 tokens (2%)
Reserved for output:  ~500 tokens (12%)
```

### Dynamic Budget Allocation
```python
def allocate_budget(total_tokens, query_tokens, system_tokens):
    reserved_output = total_tokens * 0.15
    remaining = total_tokens - query_tokens - system_tokens - reserved_output
    context_budget = remaining * 0.6
    history_budget = remaining * 0.4
    return context_budget, history_budget
```

## Multi-Turn Conversation Management

### Conversation Buffer
Keep all messages until hitting the limit, then truncate oldest:
```python
messages = [system_message]
while token_count(messages) > max_tokens:
    messages.pop(1)  # Remove oldest user/assistant pair
```

### Conversation Summary Memory
Periodically summarize the conversation:
```
Every 5 turns:
1. Summarize the conversation so far
2. Replace detailed history with summary
3. Continue with full recent turns
```

### Entity Memory
Extract and maintain key entities and facts:
```
Known entities:
- User name: Alice
- Project: RAG system for medical papers
- Tech stack: Python, ChromaDB, GPT-4
- Current task: Implementing chunking strategy
```

## RAG Context Management

### Chunk Size vs. Context Budget
- Smaller chunks = more chunks fit = broader coverage
- Larger chunks = fewer chunks = deeper context per chunk
- Sweet spot: 256-512 tokens per chunk, 5-10 chunks per query

### Metadata-Augmented Chunks
Include metadata to help the model use context effectively:
```
[Source: paper.pdf | Section: Methodology | Page: 12]
The researchers used a transformer-based architecture...

[Source: notes.md | Section: Key Findings | Date: 2024-01]
The main finding was that...
```

## Best Practices

1. Always leave 15-20% of context window for output generation
2. Monitor token usage in production systems
3. Place critical information at the start and end of context
4. Use summarization for long conversation histories
5. Implement graceful degradation when approaching limits
6. Test with inputs near the context limit for edge cases
7. Consider model-specific context handling characteristics

## References

- Liu, N. et al. (2023). "Lost in the Middle: How Language Models Use Long Contexts." TMLR.
- Anthropic. (2024). "Long Context Window Best Practices."
- OpenAI. (2024). "Managing Tokens and Context."
- Ratner, N. et al. (2023). "Parallel Context Windows for Large Language Models." ACL.
