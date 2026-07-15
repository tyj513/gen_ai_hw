# Output Formatting Techniques in Prompt Engineering

## Overview

Controlling the format of LLM outputs is crucial for building reliable applications. Output formatting techniques ensure that model responses conform to expected structures, making them easier to parse, validate, and integrate into downstream systems.

## Basic Formatting Instructions

### Bullet Points and Lists
```
List the top 5 programming languages for data science. 
Format as a numbered list with a brief description for each.
```

### Tables
```
Compare Python, R, and Julia for data science tasks. 
Present your answer as a markdown table with columns: 
Language, Strengths, Weaknesses, Learning Curve, Community Size.
```

### Structured Sections
```
Analyze this code. Structure your response with these sections:
## Summary
## Issues Found  
## Recommendations
## Corrected Code
```

## JSON Output

JSON is the most common structured output format for programmatic use.

### Basic JSON
```
Extract the following information from the text and return as JSON:
{
  "name": "string",
  "age": "number",
  "occupation": "string",
  "skills": ["string"]
}
```

### Nested JSON
```
Parse this job posting into the following JSON structure:
{
  "title": "string",
  "company": "string",
  "requirements": {
    "education": "string",
    "experience_years": "number",
    "skills": ["string"]
  },
  "benefits": ["string"],
  "salary_range": {
    "min": "number",
    "max": "number",
    "currency": "string"
  }
}
```

### JSON with Validation
```
Return valid JSON only, with no additional text or markdown formatting.
The JSON must be parseable by Python's json.loads() function.
```

## XML and YAML Output

### XML
```
Structure the response as XML:
<analysis>
  <summary>...</summary>
  <findings>
    <finding severity="high">...</finding>
  </findings>
</analysis>
```

### YAML
```
Output in YAML format:
name: ...
description: ...
parameters:
  - name: ...
    type: ...
```

## Constrained Generation Techniques

### Enum/Choice Constraints
```
Classify this email as exactly one of: 
[spam, promotional, personal, business, urgent]
Respond with only the classification label.
```

### Length Constraints
```
Summarize in exactly 3 sentences.
Keep your response under 100 words.
Provide a one-paragraph summary (50-75 words).
```

### Format Constraints
```
Respond with only a valid email address.
Provide only the SQL query, no explanation.
Return only the corrected code, no commentary.
```

## Advanced Formatting Patterns

### Template Filling
```
Fill in this template with information from the article:

Title: {title}
Author: {author}
Published: {date}
Key Points:
- {point_1}
- {point_2}
- {point_3}
Sentiment: {positive/negative/neutral}
```

### Multi-Format Output
```
Provide your analysis in two formats:
1. A brief executive summary (3 sentences)
2. A detailed technical breakdown in bullet points
```

### Delimiter-Based Parsing
```
Answer the following questions. Separate each answer with "---":
Question 1: What is X?
Question 2: How does Y work?
Question 3: Why is Z important?
```

## Model-Specific Features

### OpenAI JSON Mode
```python
response = client.chat.completions.create(
    model="gpt-4",
    response_format={"type": "json_object"},
    messages=[...]
)
```

### OpenAI Structured Outputs
```python
from pydantic import BaseModel
class Response(BaseModel):
    summary: str
    confidence: float
    categories: list[str]
```

### Claude XML Tags
Claude responds well to XML-tagged instructions:
```
<instructions>Analyze the text</instructions>
<format>
  <output_type>JSON</output_type>
  <fields>sentiment, topics, entities</fields>
</format>
<text>{input_text}</text>
```

## Error Handling for Structured Output

### Retry with Feedback
If the output doesn't match expected format:
1. Parse the output
2. If parsing fails, send the output back with error details
3. Ask the model to correct the format
4. Retry up to 3 times

### Graceful Degradation
```python
try:
    result = json.loads(response)
except json.JSONDecodeError:
    # Extract JSON from markdown code blocks
    json_match = re.search(r'```json\n(.*?)\n```', response, re.DOTALL)
    if json_match:
        result = json.loads(json_match.group(1))
```

## Best Practices

1. Always provide an example of the expected output format
2. Be explicit about what should NOT be included (e.g., "no markdown formatting")
3. Use JSON mode when available for structured outputs
4. Implement parsing with error handling
5. Test format adherence across multiple inputs
6. Consider using Pydantic models for validation
7. For complex formats, combine few-shot examples with format instructions

## References

- OpenAI. (2024). "Structured Outputs Documentation."
- Anthropic. (2024). "Claude Prompt Engineering: Output Formatting."
- Microsoft. (2023). "Guidance: A Language for Controlling Large Language Models."
