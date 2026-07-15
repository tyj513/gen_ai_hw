# Prompt Engineering for Code Generation

## Overview

Code generation is one of the most impactful applications of prompt engineering. Effective code prompts can dramatically improve developer productivity, code quality, and learning outcomes. This document covers techniques specific to using LLMs for programming tasks.

## Code Generation Prompting Strategies

### 1. Specification-First Prompting
Provide a detailed specification before asking for code:
```
Write a Python function that:
- Name: calculate_moving_average
- Input: list of floats, window size (int)
- Output: list of floats (moving averages)
- Handle edge cases: empty list, window > list length
- Time complexity: O(n)
- Use only standard library
```

### 2. Test-Driven Prompting
Provide test cases first, then ask for implementation:
```
Write a function that passes these tests:

assert calculate_moving_average([1, 2, 3, 4, 5], 3) == [2.0, 3.0, 4.0]
assert calculate_moving_average([], 3) == []
assert calculate_moving_average([1, 2], 5) == []
assert calculate_moving_average([10], 1) == [10.0]
```

### 3. Context-Aware Prompting
Provide existing code context:
```
Given this existing codebase structure:
- models/user.py: User dataclass with id, name, email
- db/connection.py: get_connection() returns a psycopg2 connection
- utils/validators.py: validate_email(email) returns bool

Write a function in services/user_service.py that creates a new user 
with email validation and database insertion.
```

### 4. Incremental Generation
Build code step by step:
```
Step 1: "Create the basic class structure for a LRU Cache"
Step 2: "Add the get method with O(1) lookup"
Step 3: "Add the put method with capacity eviction"
Step 4: "Add thread safety with a lock"
```

## Language-Specific Tips

### Python
```
Write Pythonic code following PEP 8. Use:
- Type hints for all function parameters and return values
- Dataclasses or Pydantic models for structured data
- Context managers for resource handling
- List comprehensions where appropriate
- f-strings for formatting
```

### JavaScript/TypeScript
```
Use modern TypeScript with strict mode. Prefer:
- const over let, never var
- Arrow functions for callbacks
- async/await over .then() chains
- Zod for runtime type validation
- Proper error types (not generic Error)
```

### SQL
```
Write optimized PostgreSQL queries. Requirements:
- Use CTEs for readability
- Include proper indexes suggestions
- Avoid N+1 query patterns
- Use parameterized queries (never string concatenation)
- Explain the query plan
```

## Code Review Prompting

### Bug Detection
```
Review this code for bugs. Focus on:
1. Off-by-one errors
2. Null/undefined handling
3. Race conditions
4. Memory leaks
5. SQL injection vulnerabilities

For each bug found, explain:
- What the bug is
- Why it's a problem
- The fix (with code)
```

### Performance Review
```
Analyze the time and space complexity of this code.
Identify any:
- Unnecessary iterations
- Redundant computations
- Memory-inefficient patterns
- Database query optimization opportunities

Suggest specific optimizations with benchmarks.
```

### Security Review
```
Review this code for security vulnerabilities (OWASP Top 10):
- SQL Injection
- XSS
- CSRF
- Insecure deserialization
- Broken authentication
- Sensitive data exposure

Provide severity ratings and remediation steps.
```

## Debugging with LLMs

### Error Analysis
```
I'm getting this error:

```
TypeError: Cannot read properties of undefined (reading 'map')
  at UserList (UserList.tsx:15)
  at renderWithHooks (react-dom.development.js:14985)
```

Here's the relevant code: [code]
Here's the data I'm passing: [data]

Explain the cause and provide a fix.
```

### Rubber Duck Debugging
```
I have a function that should [expected behavior] but instead 
[actual behavior]. Walk me through the code line by line, explaining 
what each line does and where the logic might diverge from intent:

[code]
```

## Code Explanation

### For Learning
```
Explain this code as if teaching a junior developer:
- What does each part do?
- Why were these design choices made?
- What patterns are being used?
- What would you change and why?
```

### For Documentation
```
Generate comprehensive docstrings for this code:
- Function purpose
- Parameter descriptions with types
- Return value description
- Raises section for exceptions
- Usage examples
Follow Google Python Style Guide format.
```

## Advanced Techniques

### Code Translation
```
Translate this Python code to Rust, maintaining:
- Equivalent functionality
- Idiomatic Rust patterns (ownership, borrowing)
- Error handling with Result types
- Proper documentation comments
```

### Refactoring
```
Refactor this code to follow SOLID principles:
- Identify violations of each principle
- Propose a refactored design
- Implement the changes
- Explain the benefits
```

### Architecture Design
```
Design a microservice architecture for an e-commerce system:
- Define service boundaries
- Specify API contracts (OpenAPI format)
- Design the data model for each service
- Identify communication patterns (sync/async)
- Include error handling and resilience patterns
```

## Common Pitfalls

1. **Underspecification**: Not enough context leads to wrong assumptions
2. **Overspecification**: Too many constraints can confuse the model
3. **Ignoring context**: Not providing existing code architecture
4. **Blind acceptance**: Not reviewing generated code for correctness
5. **Security negligence**: Not checking for vulnerabilities in generated code

## Best Practices

1. Always provide language version and framework context
2. Include type information and constraints
3. Specify error handling requirements
4. Ask for tests alongside implementation
5. Review generated code before using in production
6. Use code review prompts to validate generated code
7. Provide existing code patterns for consistency
8. Break large generation tasks into smaller steps

## References

- Chen, M. et al. (2021). "Evaluating Large Language Models Trained on Code." arXiv (Codex paper).
- Austin, J. et al. (2021). "Program Synthesis with Large Language Models." arXiv.
- GitHub. (2024). "GitHub Copilot Documentation."
- Cursor. (2024). "AI-First Code Editor Documentation."
