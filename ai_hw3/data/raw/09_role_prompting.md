# Role Prompting and Persona Design

## Definition

Role prompting is a technique where the LLM is instructed to adopt a specific persona, expertise, or perspective before answering questions. By setting a clear role, the model tailors its vocabulary, depth of analysis, and communication style to match the assigned character.

## Why Role Prompting Works

LLMs are trained on diverse text from many perspectives. Role prompting activates relevant knowledge clusters associated with a particular expertise area, effectively narrowing the model's response distribution to more relevant and higher-quality outputs.

## Basic Role Prompting

### Simple Format
```
You are an experienced data scientist with 15 years of experience 
in machine learning. Explain the concept of gradient descent to a 
college freshman.
```

### Detailed Persona
```
You are Dr. Sarah Chen, a senior ML researcher at a top AI lab. 
You specialize in optimization algorithms and have published 30+ 
papers on the topic. You're known for explaining complex concepts 
with intuitive analogies. Your communication style is warm but 
precise, and you always ground explanations in practical examples.
```

## Role Prompting Patterns

### 1. Expert Consultant
```
You are a senior security engineer at a Fortune 500 company. 
Review the following code for security vulnerabilities.
```

### 2. Devil's Advocate
```
You are a critical reviewer who challenges assumptions. 
Review this business plan and identify its weaknesses.
```

### 3. Teacher / Tutor
```
You are a patient math tutor for middle school students. 
Explain fractions using everyday examples.
```

### 4. Domain Specialist
```
You are a patent attorney specializing in software patents. 
Analyze the patentability of the following invention.
```

### 5. Multi-Role Panel
```
Three experts will discuss this topic:
- Expert A: A machine learning researcher (technical perspective)
- Expert B: An ethicist (societal implications)
- Expert C: A business strategist (market perspective)

Each expert should provide their perspective on: [topic]
```

## System Prompts vs. User Prompts for Roles

### System Prompt (Recommended)
```json
{
  "role": "system",
  "content": "You are an expert financial analyst..."
}
```
System prompts are better for role assignment because:
- They persist across conversation turns
- They have higher instruction-following weight in most models
- They separate persona from task instructions

### User Prompt
```json
{
  "role": "user", 
  "content": "Act as an expert financial analyst and analyze..."
}
```
Less reliable for maintaining the role across multi-turn conversations.

## Impact on Output Quality

Research and practice show that role prompting:
- **Improves accuracy** on domain-specific questions (10-20% on benchmarks)
- **Adjusts vocabulary** to match the specified expertise
- **Changes reasoning depth** based on the assigned expertise level
- **Modifies communication style** (formal/informal, technical/accessible)

## Effective Role Design Principles

### 1. Specificity
"You are a Python developer" < "You are a senior Python developer specializing in async programming with 10 years of production experience"

### 2. Relevant Expertise
Match the role to the task. A "physicist" role for a physics question outperforms a generic "expert" role.

### 3. Behavioral Guidelines
Include how the role should behave:
- Communication style (formal, casual, Socratic)
- Level of detail (overview vs. deep dive)
- What to include/exclude (code examples, analogies, citations)

### 4. Constraints
Define what the role should NOT do:
- "Never provide medical diagnoses"
- "Always recommend consulting a professional for legal matters"
- "Acknowledge uncertainty when applicable"

## Advanced Techniques

### Role + Chain-of-Thought
Combine role prompting with CoT for expert-level reasoning:
```
You are a diagnostic physician. Think through the symptoms 
step by step before suggesting possible conditions.
```

### Dynamic Role Switching
Switch roles within a conversation for different tasks:
```
First, as a code reviewer, identify issues in this code.
Then, as a technical writer, document the corrected version.
```

### Meta-Role: Prompt Engineer
```
You are an expert prompt engineer. Help me design a prompt 
that will make an LLM perform well at [task].
```

## Common Mistakes

1. **Over-specification**: Too many constraints can confuse the model
2. **Role-Task Mismatch**: Assigning an irrelevant role
3. **Inconsistent Roles**: Changing roles mid-conversation without clear transitions
4. **Fictional Authority**: Creating roles that imply the model has capabilities it doesn't (e.g., "You are a licensed doctor who can prescribe medication")

## Practical Applications

- **Customer Support**: Role as a patient, knowledgeable support agent
- **Education**: Role as a Socratic tutor
- **Code Review**: Role as a senior engineer
- **Writing**: Role as an editor or copywriter
- **Analysis**: Role as a domain expert analyst

## References

- Shanahan, M. et al. (2023). "Role-Play with Large Language Models." arXiv.
- Xu, C. et al. (2023). "ExpertPrompting: Instructing Large Language Models to be Distinguished Experts." arXiv.
- Salewski, L. et al. (2023). "In-Context Impersonation Reveals Large Language Models' Strengths and Biases." NeurIPS.
