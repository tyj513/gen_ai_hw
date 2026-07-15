# Structured Output and JSON Mode

## Overview

Structured output is the practice of constraining LLM responses to follow a predefined schema. This is essential for integrating LLMs into software pipelines where downstream systems expect specific data formats like JSON, XML, or typed objects.

## Why Structured Output Matters

### Integration with Software Systems
Most applications need machine-readable outputs, not free-form text. Structured output enables:
- Database insertion
- API response formatting
- Frontend rendering
- Pipeline chaining
- Automated validation

### Reliability
Free-form text outputs are unpredictable. Structured output provides:
- Guaranteed format compliance
- Type safety
- Easier error handling
- Consistent field presence

## Approaches to Structured Output

### 1. Prompt-Based (Instruction Only)
```
Extract the following as valid JSON:
{
  "name": "string",
  "email": "string", 
  "age": "integer"
}
Input: "John Smith, age 35, can be reached at john@example.com"
```

Reliability: ~85-95% depending on model and complexity.

### 2. JSON Mode (Model Feature)
OpenAI and other providers offer a JSON mode:
```python
response = client.chat.completions.create(
    model="gpt-4o",
    response_format={"type": "json_object"},
    messages=[{"role": "user", "content": "..."}]
)
```
Guarantees valid JSON but doesn't enforce a specific schema.

### 3. Structured Outputs (Schema Enforcement)
```python
from pydantic import BaseModel

class Person(BaseModel):
    name: str
    email: str
    age: int
    skills: list[str]

response = client.beta.chat.completions.parse(
    model="gpt-4o",
    response_format=Person,
    messages=[...]
)
person = response.choices[0].message.parsed
```
Guarantees both valid JSON AND schema compliance.

### 4. Grammar-Based Constraints
Tools like GBNF grammars (llama.cpp) or Outlines force the model to only generate tokens that match a given grammar.

### 5. Function Calling / Tool Use
Define tools with typed parameters:
```python
tools = [{
    "type": "function",
    "function": {
        "name": "extract_person",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            },
            "required": ["name", "age"]
        }
    }
}]
```

## Schema Design Best Practices

### Use Clear Field Names
```json
// Good
{"publication_date": "2024-01-15", "author_name": "John Smith"}

// Bad
{"pd": "2024-01-15", "an": "John Smith"}
```

### Provide Field Descriptions
```python
class Article(BaseModel):
    title: str = Field(description="The article headline")
    summary: str = Field(description="A 2-3 sentence summary")
    sentiment: str = Field(description="One of: positive, negative, neutral")
    confidence: float = Field(description="Confidence score between 0 and 1")
```

### Use Enums for Constrained Values
```python
class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
```

### Handle Optional Fields
```python
class Contact(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    company: Optional[str] = None
```

## Error Handling and Validation

### Retry Pattern
```python
def extract_with_retry(text, schema, max_retries=3):
    for attempt in range(max_retries):
        response = call_llm(text, schema)
        try:
            result = schema.model_validate_json(response)
            return result
        except ValidationError as e:
            # Include error in next attempt
            text += f"\nPrevious attempt had errors: {e}"
    raise ExtractionError("Failed after max retries")
```

### Graceful Degradation
```python
try:
    result = json.loads(response)
except json.JSONDecodeError:
    # Try to extract JSON from markdown code block
    match = re.search(r'```json\n(.*?)\n```', response, re.DOTALL)
    if match:
        result = json.loads(match.group(1))
    else:
        result = {"raw_text": response, "parse_error": True}
```

## Comparison of Approaches

| Approach | Reliability | Flexibility | Latency | Model Support |
|----------|------------|-------------|---------|---------------|
| Prompt-based | Medium | High | Normal | All models |
| JSON mode | High | Medium | Normal | GPT-4, Claude |
| Structured Output | Very High | Low | Normal | GPT-4o |
| Grammar constraints | Very High | Medium | Slight overhead | Open-source |
| Function calling | High | Medium | Normal | GPT-4, Claude, Gemini |

## Advanced Patterns

### Streaming Structured Output
Parse JSON incrementally as tokens are generated.

### Nested Structures
Handle deeply nested objects with clear schema definitions.

### Array Extraction
Extract multiple items from text into arrays.

### Union Types
Handle outputs that can be one of several types.

## Practical Tips

1. Always provide example outputs in the prompt
2. Use Pydantic models for type-safe parsing
3. Implement retry logic with error feedback
4. Start simple and add complexity as needed
5. Validate outputs before using in downstream systems
6. Log parsing failures for continuous improvement
7. Consider streaming for large structured outputs

## References

- OpenAI. (2024). "Structured Outputs Documentation."
- Willard, B. and Louf, R. (2023). "Efficient Guided Generation for Large Language Models." arXiv.
- Pydantic. (2024). "Pydantic V2 Documentation."
