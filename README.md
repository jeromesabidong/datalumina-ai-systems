# AI Systems (Notes)

Notes from Datalumina - How to build Effective AI Agents (without the hype)

_Reference_: [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)

## Workflows vs Agents

- **Workflows** - LLMs and tools are orchestrated through predefined code paths
- **Agents** - systems where LLMs dynamically direct their own processes and tool usage, maintaining control to accomplish tasks

Basically Agents can determine tools and Workflows to accomplish tasks.

Simple processeses might not even need Agents. Tuning prompts and managing context is usually enough.

## Basic Building Block: Augmented LLM

Basic pattern for LLM usage.

1. Start with LLM
2. Augment with
    a. Retrieval - like a database, documents - for long-term memory, not within immediate context
    b. Tools - services or APIs that are available for the agent
    c. Memory - past interactions w/ the LLMs

## Workflow Patterns

### Prompt Chaining

Chaining together multiple calls to an LLM with context of previous generated information.

### Routing

For larger tasks spanning several contexts. We let the LLM decide the direction for the workflow.

### Parallelization

Unlike Prompt Chaining where the call is series, the LLM calls are in parallel. 

Unlike Routing, all routes are being run in parallel instead of choosing which route to choose. 

### Orchestrator-workers

An orchestrator works to handle LLMs which may run in series or parallel and the orchestrator finally synthesizes the final output.

### Evaluator-optimizer

Let the LLM create an output that passes the output to another LLM to improve that until the evaluator accepts it as a final output. 

## Agent Patterns

Focuses on Agentic Loop: LLM does an action and gets the feedback then it decides whether to continue with a new iteration or feedback loop until it decides to stop. 

We don't know when it will be satisfied that it reached the goal.

**Caveat** for most projects is that you would need simpler automations or workflow patterns.

### Personal Notes

What matters is the structure so that Agent can be autonomous and bound. Start simple and optimize as you go. 

### Tips

- **Be careful with Agent Frameworks**. Start with the core concepts and with something simple.
- **Prioritize deterministic Workflows instead of Agent frameworks**. Start in a scope and go vertically then once that vertical is "taken care of" then move to the next vertical.
- **Scaling matters as well**. Optimise for thousands of users and look into optimisation techniques.
- **Start with having robust evals**. "If you were to change your sys prompt, could you say for sure that that it's going to improve your application beyond just a fact check."
- **Use guardrails for LLMs**. Before sending your data back to the customer, have another LLM whether we can send this back to the customer.