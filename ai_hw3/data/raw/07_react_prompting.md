# ReAct: Reasoning and Acting with LLMs

## Definition

ReAct (Reasoning + Acting) is a prompting paradigm introduced by Yao et al. (2023) that combines chain-of-thought reasoning with action execution. Instead of just reasoning about a problem, ReAct-prompted LLMs alternate between thinking (reasoning traces) and acting (executing actions like search, lookup, or computation).

## The ReAct Framework

ReAct interleaves two types of outputs:
1. **Thought**: Reasoning about the current state and what to do next
2. **Action**: An executable action (e.g., Search[query], Lookup[term], Finish[answer])

### Example: Question Answering with Wikipedia

```
Question: What is the elevation range for the area that the eastern sector 
of the Colorado orogeny extends into?

Thought 1: I need to search Colorado orogeny, find the area that the eastern 
sector extends into, then find the elevation range of that area.
Action 1: Search[Colorado orogeny]
Observation 1: The Colorado orogeny was an episode of mountain building...
The eastern sector extends into the High Plains.

Thought 2: The eastern sector extends into the High Plains. I need to find 
the elevation range of the High Plains.
Action 2: Search[High Plains]
Observation 2: High Plains refers to one of the Great Plains subregions... 
The elevation ranges from around 1,800 to 7,000 feet.

Thought 3: The elevation range of the High Plains is 1,800 to 7,000 feet.
Action 3: Finish[1,800 to 7,000 feet]
```

## Key Advantages

### 1. Grounded Reasoning
By interacting with external tools, ReAct reduces hallucination. The model's reasoning is grounded in real data retrieved through actions.

### 2. Interpretability
The explicit thought-action-observation trace makes the reasoning process transparent and debuggable.

### 3. Flexibility
ReAct can interface with various tools:
- Search engines (Wikipedia, Google)
- Databases and APIs
- Code interpreters
- Calculators
- File systems

### 4. Error Recovery
If an action returns unexpected results, the model can reason about the issue and try alternative actions.

## ReAct vs. Other Approaches

| Approach | Reasoning | Acting | Grounding |
|----------|-----------|--------|-----------|
| Standard Prompting | No | No | No |
| CoT | Yes | No | No |
| Action-Only | No | Yes | Partial |
| ReAct | Yes | Yes | Yes |

## Performance Results

Yao et al. (2023) showed that ReAct outperforms:
- Chain-of-thought prompting on knowledge-intensive tasks (HotpotQA, FEVER)
- Action-only agents on tasks requiring reasoning
- Both approaches when combined with self-consistency

Key results:
- **HotpotQA**: 33.9% (CoT) → 34.3% (ReAct)
- **FEVER**: 56.3% (CoT) → 64.6% (ReAct)

## Implementation Patterns

### Tool Definition
Define available tools clearly in the system prompt:
```
You have access to the following tools:
1. Search[query]: Searches for information about the query
2. Lookup[keyword]: Looks up a keyword in the current page
3. Calculate[expression]: Evaluates a mathematical expression
4. Finish[answer]: Provides the final answer
```

### Prompting Strategy
Provide 2-3 ReAct examples showing the thought-action-observation cycle, then present the actual question.

### Action Parsing
Implement robust parsing to extract action names and arguments from the model's output.

## ReAct in Modern Agent Systems

ReAct has become foundational for AI agent architectures:
- **LangChain Agents**: Use ReAct-style prompting for tool selection
- **AutoGPT**: Employs reasoning-action loops
- **OpenAI Function Calling**: Inspired by the ReAct paradigm
- **Claude Tool Use**: Follows similar reasoning-action patterns

## Best Practices

1. Define tools clearly with descriptions and expected inputs
2. Provide diverse ReAct examples covering different tools
3. Include error-handling examples (what to do when an action fails)
4. Limit the number of actions to prevent infinite loops
5. Use structured output for action parsing
6. Implement observation truncation for long tool outputs
7. Consider ReAct + Self-Consistency for improved accuracy

## Limitations

1. Higher latency due to multiple LLM calls and tool executions
2. Requires external tool infrastructure
3. May enter reasoning loops without proper termination conditions
4. Tool errors can cascade through the reasoning chain
5. More complex to implement than simple prompting

## References

- Yao, S. et al. (2023). "ReAct: Synergizing Reasoning and Acting in Language Models." ICLR.
- Schick, T. et al. (2023). "Toolformer: Language Models Can Teach Themselves to Use Tools." NeurIPS.
- Chase, H. (2022). "LangChain: Building applications with LLMs through composability."
