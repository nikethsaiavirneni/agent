# Math Team

Swarm team for handling mathematical calculations.

## Structure

- **Planner Agent**: Breaks down math problems into steps
- **Calculator Agent**: Executes calculations using calculator tool
- **Explainer Agent**: Explains results clearly

## Dependencies

- `strands_tools.calculator` - Calculator tool

## Usage

```python
from teams.math_team import math_team

# Use in Graph
builder.add_node(math_team, "math_team")
```

## Workflow

```
Math Problem
    ↓
Planner (analyzes & creates plan)
    ↓
Calculator (performs calculations)
    ↓
Explainer (explains results)
```
