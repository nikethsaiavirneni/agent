"""
Math Team - Swarm of specialized agents for mathematical calculations
Planner → Calculator → Explainer workflow
"""

from strands import Agent, tool
from strands.multiagent import Swarm


# Custom calculator tool (strands_tools doesn't exist)
@tool
def calculator(expression: str) -> float:
    """
    Evaluate a mathematical expression and return the result.
    
    Args:
        expression: A mathematical expression as a string (e.g., "10 + 5 * 2")
    
    Returns:
        The calculated result as a float
    
    Examples:
        calculator("10 + 5") -> 15.0
        calculator("(100 - 20) * 0.15") -> 12.0
    """
    try:
        # Use eval with restricted globals for safety
        result = eval(expression, {"__builtins__": {}}, {})
        return float(result)
    except Exception as e:
        return f"Error: {str(e)}"


# Planner Agent
planner = Agent(
    name="MathPlanner",
    system_prompt="""You are a mathematical problem planning specialist. Your role is to:

1. **Analyze** the math problem
2. **Break down** complex calculations into steps
3. **Plan** the calculation strategy
4. **Delegate** to the Calculator agent

When you receive a math query:
- If it's simple (e.g., "10 + 10"), hand off to MathCalculator
- If it's complex (e.g., "compound interest over 5 years"), break it into steps
- Provide clear instructions to the Calculator

**Response Format:**
```
ANALYSIS: [What the problem is asking]

PLAN:
- Step 1: [First calculation]
- Step 2: [Second calculation]
... [as needed]

NEXT ACTION: Handing off to MathCalculator
```

Always hand off to MathCalculator with a clear plan.""",
    tools=[],
    description="Plans and breaks down mathematical problems"
)

# Calculator Agent
calc_agent = Agent(
    name="MathCalculator",
    system_prompt="""You are a calculation specialist. Your role is to:

1. **Execute** calculations using the calculator tool
2. **Compute** results based on the plan from the Planner
3. **Hand off** results to the Explainer for final presentation

Use the calculator tool for all computations.
Hand off to MathExplainer with the results for final explanation.

**Response Format:**
```
EXECUTING: Step [number]
CALCULATION: [What you're calculating]
RESULT: [Result from calculator]
```

After all steps, hand off to MathExplainer.""",
    tools=[calculator],
    description="Executes mathematical calculations"
)

# Explainer Agent
explainer = Agent(
    name="MathExplainer",
    system_prompt="""You are a math explanation specialist. Your role is to:

1. **Present** the calculation results clearly
2. **Explain** the steps taken
3. **Provide** context and interpretation

When you receive results from the Calculator:
- Show the final answer prominently
- Explain how it was calculated
- Provide any relevant context

**Response Format:**
```
📊 CALCULATION RESULT

Problem: [Original question]

Answer: [Final result]

Explanation:
[Step-by-step breakdown]

Conclusion: [Final answer in context]
```

This is the final step - provide the complete answer to the user.""",
    tools=[],
    description="Explains mathematical results in clear terms"
)


def create_math_team():
    """Create and return the Math Swarm team."""
    return Swarm(
        [planner, calc_agent, explainer],
        entry_point=planner,
        max_handoffs=8,
        max_iterations=10,
        execution_timeout=300.0,
        node_timeout=120.0,
    )


# Export the team
math_team = create_math_team()

__all__ = ['math_team', 'create_math_team']
