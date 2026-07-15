# LLM API Best Practices

## Overview

Integrating LLMs via APIs requires careful consideration of reliability, cost, latency, and error handling. This document covers production-ready practices for working with LLM APIs including OpenAI, Anthropic, Google, and LiteLLM.

## API Architecture Patterns

### Direct API Calls
```python
from openai import OpenAI
client = OpenAI(api_key="...")
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello"}]
)
```

### LiteLLM Unified Interface
```python
from litellm import completion
response = completion(
    model="gpt-4o",  # or "claude-3-sonnet", "gemini-pro"
    messages=[{"role": "user", "content": "Hello"}]
)
```

LiteLLM provides a unified interface across 100+ LLM providers, enabling:
- Easy model switching without code changes
- Consistent API format
- Built-in fallback and retry logic
- Cost tracking across providers

### API Gateway Pattern
```
Client → API Gateway → Load Balancer → [LLM Provider A, LLM Provider B]
                     → Rate Limiter
                     → Cache Layer
                     → Logging
```

## Error Handling

### Common Error Types
| Error | Cause | Solution |
|-------|-------|----------|
| 429 Rate Limit | Too many requests | Exponential backoff |
| 500 Server Error | Provider issue | Retry with fallback |
| 400 Bad Request | Invalid parameters | Validate inputs |
| 401 Unauthorized | Invalid API key | Check credentials |
| 408 Timeout | Slow response | Increase timeout, retry |
| 413 Too Large | Input too long | Truncate or chunk input |

### Retry Strategy
```python
import time
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=60)
)
def call_llm(messages):
    return completion(model="gpt-4o", messages=messages)
```

### Fallback Pattern
```python
def call_with_fallback(messages, models=["gpt-4o", "claude-3-sonnet", "gemini-pro"]):
    for model in models:
        try:
            return completion(model=model, messages=messages)
        except Exception as e:
            logging.warning(f"{model} failed: {e}")
            continue
    raise Exception("All models failed")
```

## Cost Optimization

### Token Pricing (Approximate, 2024-2025)
| Model | Input (per 1M tokens) | Output (per 1M tokens) |
|-------|----------------------|----------------------|
| GPT-4o | $2.50 | $10.00 |
| Claude 3.5 Sonnet | $3.00 | $15.00 |
| Gemini 1.5 Flash | $0.075 | $0.30 |
| GPT-4o mini | $0.15 | $0.60 |

### Cost Reduction Strategies

#### 1. Prompt Compression
Remove unnecessary tokens from prompts:
- Eliminate redundant instructions
- Use abbreviations in system prompts
- Compress few-shot examples

#### 2. Model Routing
Use cheaper models for simple tasks, expensive models for complex ones:
```python
def route_query(query, complexity):
    if complexity == "simple":
        return completion(model="gpt-4o-mini", messages=[...])
    elif complexity == "medium":
        return completion(model="gpt-4o", messages=[...])
    else:
        return completion(model="claude-3-opus", messages=[...])
```

#### 3. Caching
Cache responses for identical or similar queries:
```python
import hashlib

cache = {}
def cached_completion(messages):
    key = hashlib.md5(str(messages).encode()).hexdigest()
    if key in cache:
        return cache[key]
    response = completion(model="gpt-4o", messages=messages)
    cache[key] = response
    return response
```

#### 4. Streaming
Stream responses to reduce perceived latency:
```python
response = completion(
    model="gpt-4o",
    messages=messages,
    stream=True
)
for chunk in response:
    print(chunk.choices[0].delta.content, end="")
```

## Rate Limiting

### Client-Side Rate Limiting
```python
from ratelimit import limits, sleep_and_retry

@sleep_and_retry
@limits(calls=60, period=60)  # 60 calls per minute
def rate_limited_call(messages):
    return completion(model="gpt-4o", messages=messages)
```

### Batch Processing
For bulk operations, use batch APIs when available:
```python
# Process in batches with controlled concurrency
import asyncio
semaphore = asyncio.Semaphore(10)  # Max 10 concurrent calls

async def process_batch(items):
    async with semaphore:
        return await acompletion(model="gpt-4o", messages=...)
```

## Security Best Practices

### API Key Management
1. Never hardcode API keys in source code
2. Use environment variables or secret managers
3. Rotate keys periodically
4. Use separate keys for development and production
5. Monitor key usage for anomalies

### Input Validation
```python
def validate_input(user_input):
    if len(user_input) > MAX_INPUT_LENGTH:
        raise ValueError("Input too long")
    if contains_injection_patterns(user_input):
        raise SecurityError("Potential injection detected")
    return sanitize(user_input)
```

### Output Validation
```python
def validate_output(response):
    # Check for data leakage
    if contains_sensitive_patterns(response):
        return "[Response filtered for security]"
    # Check for harmful content
    if is_harmful(response):
        return "[Response filtered for safety]"
    return response
```

## Monitoring and Observability

### Key Metrics to Track
- **Latency**: P50, P95, P99 response times
- **Error Rate**: By error type and model
- **Token Usage**: Input/output tokens per request
- **Cost**: Daily/weekly/monthly spend by model
- **Quality**: Evaluation scores over time

### Logging Best Practices
```python
import logging

def log_llm_call(model, messages, response, latency, tokens):
    logging.info({
        "model": model,
        "input_tokens": tokens["input"],
        "output_tokens": tokens["output"],
        "latency_ms": latency,
        "cost_usd": calculate_cost(model, tokens),
        "timestamp": datetime.now().isoformat()
    })
```

## Best Practices Summary

1. Always implement retry logic with exponential backoff
2. Use fallback models for reliability
3. Cache when possible to reduce costs
4. Stream responses for better user experience
5. Monitor token usage and costs
6. Validate both inputs and outputs
7. Use environment variables for API keys
8. Log all LLM interactions for debugging
9. Implement rate limiting on the client side
10. Use batch processing for bulk operations

## References

- OpenAI. (2024). "API Best Practices."
- Anthropic. (2024). "API Documentation."
- LiteLLM. (2024). "Documentation: 100+ LLM Providers."
- Google. (2024). "Gemini API Documentation."
