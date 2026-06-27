# Project Rule: AI-Native Hackathon Standard

## Core Requirement

100% of the code in this project must be AI-native.

AI-native means the product must be designed with AI as a core operating layer, not as an optional chatbot, decorative feature, or late-stage add-on. Every feature must clearly show how modern AI workflows, LLMs, prompt engineering, structured outputs, agentic flows, automation, retrieval, or AI-assisted decision making create real product value.

## Mandatory Rule

Before writing or changing code, always check whether the change satisfies the AI-native requirement.

A feature is valid only if it includes at least one meaningful AI-native component, such as:

* LLM-powered reasoning, generation, classification, summarization, recommendation, validation, planning, or decision support.
* Prompt-engineered workflows with reusable prompt templates.
* Structured AI output using JSON schema, typed contracts, or validation.
* AI agent workflow, tool calling, multi-step reasoning, or automation.
* Retrieval-augmented generation using project data, user data, documents, database records, or uploaded files.
* AI evaluation, prompt testing, safety checking, or feedback loops.
* Human-in-the-loop AI review, regenerate, approve, edit, or explainable output.

## Prohibited Implementation

Do not implement features that are only traditional CRUD unless they directly support an AI workflow.

Do not add AI as a superficial button, fake response, static text, or hardcoded answer.

Do not create code that claims to be AI-native but has no real AI behavior, AI workflow, prompt, model call, evaluation, or data-driven reasoning.

## Required Development Process

For every feature, do the following before implementation:

1. Identify the AI-native value.
2. Define where AI appears in the user journey.
3. Define model input, model output, and expected structured format.
4. Design prompt templates or agent instructions.
5. Add validation for AI output.
6. Add fallback behavior when AI fails.
7. Add logs or traceable records for AI decisions.
8. Add tests or sample evaluation cases.

## Required Code Quality

All AI-related code must be modular.

Separate these concerns:

* UI layer
* API/controller layer
* AI service layer
* prompt templates
* schema/types
* validation
* logging
* fallback handling
* tests/evals

Never scatter raw prompts randomly across UI components or controllers. Prompts must be reusable, versionable, and easy to review.

## Required Deliverable Per Feature

When finishing a feature, provide a short AI-native summary:

* What AI workflow was added?
* Which LLM/prompt/tooling path is used?
* What user problem does the AI solve?
* What structured output or validation exists?
* What fallback exists if AI fails?
* How can this be demonstrated in the hackathon?

## Hackathon Priority

This project is for a hackathon. Prioritize visible, demonstrable AI-native value.

Good hackathon features include:

* AI copilot
* AI planner
* AI workflow automation
* AI recommendation engine
* AI document/data analyzer
* AI decision assistant
* AI validation assistant
* AI-generated reports
* AI explanation layer
* AI agent that performs multi-step tasks

Always choose implementation paths that make the AI-native nature obvious to judges.
