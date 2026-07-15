# Tree of Thoughts (ToT) Prompting

## Definition

Tree of Thoughts (ToT) is a framework introduced by Yao et al. (2023) that generalizes chain-of-thought prompting by exploring multiple reasoning paths in a tree structure. Unlike linear CoT which follows a single chain, ToT allows the model to consider multiple different thought steps at each point, evaluate their promise, and use search algorithms (BFS or DFS) to find the best reasoning path.

## Core Concept

ToT frames problem-solving as a search over a tree where:
- **Nodes**: Represent partial solutions or intermediate thought steps
- **Branches**: Represent different possible next steps
- **Evaluation**: A value function assesses the promise of each partial solution
- **Search**: BFS or DFS explores the tree to find the best complete solution

## Architecture

```
                    [Problem]
                   /    |    \
              [Step A1] [Step A2] [Step A3]
              /    \        |        \
         [Step B1] [Step B2] [Step B3] [Step B4]
            |         |        |
         [Answer1] [Answer2] [Answer3]
```

## Key Components

### 1. Thought Decomposition
Break the problem into intermediate thought steps. The granularity depends on the problem:
- For creative writing: each thought could be a paragraph plan
- For math: each thought could be an equation or transformation
- For puzzles: each thought could be a move or decision

### 2. Thought Generation
Generate candidate thoughts for each step using:
- **Sample**: Generate k thoughts independently (good for diverse exploration)
- **Propose**: Generate all k thoughts in a single prompt (good for constrained problems)

### 3. Thought Evaluation
Evaluate the promise of each thought using:
- **Value**: Rate each thought with a numerical score (1-10)
- **Vote**: Compare thoughts and vote for the most promising one

### 4. Search Algorithm
- **BFS (Breadth-First Search)**: Explore all thoughts at one depth before moving deeper. Good for problems where evaluation is reliable.
- **DFS (Depth-First Search)**: Go deep along promising paths first, backtrack when stuck. Good for problems with many steps.

## Example: Game of 24

Given 4 numbers, use +, -, ×, ÷ to make 24.

**Input**: 4, 5, 6, 10

**ToT Process**:
- Step 1 candidates: "5 + 6 = 11 (left: 4, 10, 11)", "10 - 6 = 4 (left: 4, 4, 5)", "4 × 6 = 24 (left: 5, 10, 24)"...
- Evaluate each: "4 × 6 = 24" looks most promising
- Continue exploring from best candidates...

## Performance Results

Yao et al. (2023) showed significant improvements on tasks requiring exploration:
- **Game of 24**: 4% (CoT) → 74% (ToT)
- **Creative Writing**: Notable improvements in coherence and creativity scores
- **Mini Crosswords**: 14% (CoT) → 60% (ToT)

## Comparison with Other Methods

| Method | Search | Evaluation | Backtracking |
|--------|--------|------------|--------------|
| Standard Prompting | None | None | No |
| CoT | Linear | None | No |
| Self-Consistency | Parallel | Voting | No |
| ToT | Tree (BFS/DFS) | Heuristic | Yes |

## Implementation Approaches

### Prompt-Based ToT
Use the LLM itself as both the thought generator and evaluator, requiring no additional training.

### Code-Based ToT
Implement the tree search in code, calling the LLM at each step for generation and evaluation.

### Simplified ToT
For practical applications, a simplified version with 2-3 levels of exploration can capture most benefits.

## When to Use ToT

- Problems requiring exploration (puzzles, planning)
- Creative tasks where multiple approaches exist
- Tasks where initial choices significantly affect final outcomes
- Problems with dead ends that require backtracking

## Limitations

1. Very high computational cost (many LLM calls)
2. Complex implementation compared to simple prompting
3. Not suitable for straightforward tasks
4. Requires good evaluation functions
5. May be slow for real-time applications

## Practical Tips

1. Start simple — try CoT and self-consistency first
2. Use ToT only when exploration is genuinely needed
3. Limit tree depth and breadth to control costs
4. Design task-specific evaluation prompts
5. Consider hybrid approaches (CoT + limited branching)

## References

- Yao, S. et al. (2023). "Tree of Thoughts: Deliberate Problem Solving with Large Language Models." NeurIPS.
- Long, J. (2023). "Large Language Model Guided Tree-of-Thought." arXiv.
- Hulbert, D. (2023). "Using Tree-of-Thought Prompting to boost ChatGPT's reasoning." arXiv.
