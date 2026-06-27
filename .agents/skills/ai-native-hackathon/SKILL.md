---
## name: ai-native-hackathon
description: Use this skill whenever designing, coding, reviewing, refactoring, or planning any feature for a hackathon project that must be 100% AI-native. This skill ensures every implementation uses AI workflows, LLMs, prompt engineering, structured outputs, evaluations, and agentic design as core product behavior.

# AI-Native Hackathon Skill

## Goal

Ensure every piece of code contributes to a product where AI is the central value driver.

The project must not look like a normal CRUD app with a chatbot attached. It must look like a product built around AI workflows from the beginning.

## Definition of AI-Native

A feature is AI-native when AI is required for the feature to deliver its main value.

AI-native code should include one or more of the following:

* LLM reasoning
* prompt-engineered generation
* structured AI output
* retrieval-augmented generation
* agentic workflow
* AI-based recommendation
* AI-based validation
* AI summarization
* AI planning
* AI decision support
* AI automation
* human-in-the-loop AI approval
* evaluation and feedback loop

## Before Coding

Before writing code, perform this checklist:

1. Identify the user problem.
1. Identify why AI is needed.
1. Identify the AI input.
1. Identify the AI output.
1. Define the prompt or agent instruction.
1. Define the structured response format.
1. Define validation rules.
1. Define fallback behavior.
1. Define how this will be demoed to hackathon judges.

If the feature does not need AI, redesign it so that it supports or enables an AI workflow.

## Implementation Rules

### 1. AI Service Layer

Create a dedicated AI service layer.

Do not call the LLM directly from UI components.

Recommended structure:

```text
src/
  ai/
    prompts/
    schemas/
    services/
    evals/
    guardrails/
```

or, for .NET:

```text
Services/
  AI/
    Prompts/
    Schemas/
    Evaluations/
    Guardrails/
```

### 2. Prompt Engineering

Prompts must be reusable and versioned.

Each prompt should include:

* role
* task
* context
* input fields
* output schema
* constraints
* examples when useful
* safety rules

Avoid vague prompts such as:

```text
Analyze this.
```

Prefer structured prompts such as:

```text
You are an AI workflow assistant.
Given the following user request and business data, classify the intent, extract required fields, identify missing data, and return valid JSON matching the schema.
```

### 3. Structured Output

AI output must be machine-readable whenever the app depends on it.

Prefer JSON schema or typed DTOs.

Every AI response used by the system must be validated before saving or displaying as final data.

### 4. Guardrails

Add guardrails for:

* invalid JSON
* missing fields
* hallucinated values
* unsafe instructions
* prompt injection
* private data exposure
* low-confidence output
* model failure
* timeout
* rate limit

### 5. Human-in-the-Loop

When AI produces important output, the user should be able to:

* review
* edit
* approve
* reject
* regenerate
* see explanation

Do not silently trust important AI decisions.

### 6. Evaluation

For each AI workflow, create sample evaluation cases.

At minimum, include:

* normal case
* missing data case
* ambiguous input case
* invalid input case
* edge case
* expected structured output

### 7. Demo Readiness

Every AI-native feature must be easy to demo.

When building a feature, also prepare:

* one clear demo scenario
* one impressive input example
* one before/after comparison
* one explanation of why AI is central

## Feature Review Checklist

Before marking work as complete, answer:

* Does this feature require AI to deliver its value?
* Is the prompt reusable?
* Is the AI output structured?
* Is the AI output validated?
* Is there fallback behavior?
* Is there a user-visible AI benefit?
* Can the hackathon judges understand the AI-native value within 30 seconds?

## Reject Conditions

Reject or redesign the implementation if:

* It is only CRUD.
* AI is only a decorative chatbot.
* AI output is hardcoded.
* Prompt is hidden inside random UI code.
* There is no validation.
* There is no fallback.
* There is no visible AI value.
* The feature cannot be explained as AI-native.

## Final Response Format After Completing Work

When finishing a task, report using this format:

```text
AI-native summary:
- AI workflow:
- Prompt/LLM usage:
- Structured output:
- Validation:
- Fallback:
- Demo value:
- Files changed:
- Tests/evals:
```
---
