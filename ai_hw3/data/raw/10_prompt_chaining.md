# Prompt Chaining

## Definition

Prompt chaining is a technique where a complex task is decomposed into a sequence of simpler subtasks, each handled by a separate prompt. The output of one prompt becomes the input for the next, creating a pipeline that produces higher-quality results than a single monolithic prompt.

## Why Prompt Chaining Works

### Cognitive Load Reduction
Just as humans break complex tasks into steps, LLMs perform better when each prompt focuses on a single, well-defined subtask.

### Quality Control
Each step can be validated before proceeding, allowing for error correction at intermediate stages.

### Modular Design
Individual prompts can be optimized, tested, and swapped independently.

## Common Chaining Patterns

### 1. Sequential Chain
```
Input → Prompt A → Output A → Prompt B → Output B → Prompt C → Final Output
```

Example: Document Analysis Pipeline
- Step 1: Extract key facts from the document
- Step 2: Categorize the extracted facts by topic
- Step 3: Generate a structured summary from categorized facts

### 2. Conditional Chain
```
Input → Prompt A → [If condition] → Prompt B1 OR Prompt B2 → Output
```

Example: Customer Support Routing
- Step 1: Classify the customer's issue (billing, technical, general)
- Step 2a: If billing → use billing-specific prompt
- Step 2b: If technical → use technical troubleshooting prompt

### 3. Parallel Chain
```
Input → [Prompt A, Prompt B, Prompt C] → Aggregation Prompt → Output
```

Example: Multi-perspective Analysis
- Parallel: Analyze from technical, business, and user perspectives
- Aggregation: Synthesize all perspectives into a unified recommendation

### 4. Iterative Chain
```
Input → Prompt A → Check → [If not satisfactory] → Prompt A (revised) → Check → Output
```

Example: Code Generation with Testing
- Step 1: Generate code
- Step 2: Generate test cases
- Step 3: Evaluate code against tests
- Step 4: If tests fail, regenerate code with error feedback

## Implementation Example: Research Paper Summarization

### Step 1: Section Extraction
```
Extract the following sections from this research paper:
- Title and authors
- Abstract
- Key methodology
- Main results
- Conclusions
```

### Step 2: Key Insight Identification
```
Given the following paper sections, identify:
- The 3 most important findings
- The novel contribution compared to prior work
- Any limitations acknowledged by the authors
[Insert output from Step 1]
```

### Step 3: Summary Generation
```
Using the following key insights, write a 200-word summary 
suitable for a non-technical audience:
[Insert output from Step 2]
```

## Best Practices

### 1. Clear Handoff
Each prompt should clearly specify what it expects as input and what it should produce as output.

### 2. Error Handling
Include checks between steps:
- Validate output format
- Check for completeness
- Verify logical consistency

### 3. Context Management
Decide what context to pass between steps:
- **Full context**: Pass everything (token-heavy but complete)
- **Summarized context**: Pass a summary (efficient but may lose detail)
- **Selective context**: Pass only relevant parts (balanced approach)

### 4. Step Granularity
Find the right balance:
- Too few steps: Each step is too complex
- Too many steps: Overhead and error accumulation
- Typical: 3-5 steps for most tasks

## Prompt Chaining vs. Single Prompt

| Aspect | Single Prompt | Prompt Chaining |
|--------|--------------|-----------------|
| Complexity handling | Limited | Excellent |
| Token efficiency | Better | Worse (cumulative) |
| Debuggability | Low | High |
| Latency | Lower | Higher |
| Quality ceiling | Moderate | High |
| Flexibility | Low | High |

## Tools and Frameworks

Several frameworks support prompt chaining:
- **LangChain**: LCEL (LangChain Expression Language) for composable chains
- **LlamaIndex**: Query pipelines for RAG chains
- **Semantic Kernel**: Orchestration of AI functions
- **Prefect / Airflow**: For production pipeline orchestration

## Advanced Patterns

### Self-Critique Chain
1. Generate initial output
2. Critique the output (identify issues)
3. Revise based on critique
4. Repeat until satisfactory

### Verification Chain
1. Generate answer
2. Generate verification questions about the answer
3. Answer verification questions using original sources
4. Revise if inconsistencies found

### Decomposition Chain
1. Break complex question into sub-questions
2. Answer each sub-question independently
3. Synthesize sub-answers into final response

## Practical Tips

1. Start with 2-3 steps and add complexity as needed
2. Log intermediate outputs for debugging
3. Set clear quality gates between steps
4. Consider caching intermediate results for efficiency
5. Use different models for different steps (e.g., fast model for classification, powerful model for generation)
6. Implement timeout and retry logic for production systems

## References

- Wu, T. et al. (2022). "AI Chains: Transparent and Controllable Human-AI Interaction by Chaining Large Language Model Prompts." CHI.
- Chase, H. (2022). "LangChain Documentation: Chains."
- Khattab, O. et al. (2023). "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines."
