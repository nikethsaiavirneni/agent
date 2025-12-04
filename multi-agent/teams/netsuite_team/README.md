# NetSuite Team

Swarm team for handling NetSuite ERP queries.

## Structure

- **Planner Agent**: Breaks down queries into subtasks
- **Executor Agent**: Executes subtasks using `query_netsuite` tool
- **Reporter Agent**: Synthesizes results into final report

## Dependencies

- `url4.py` - NetSuite query processor (in parent directory)
- `prompt3.py` - System prompts (in parent directory)

## Usage

```python
from teams.netsuite_team import netsuite_team

# Use in Graph
builder.add_node(netsuite_team, "netsuite_team")
```

## Workflow

```
User Query
    ↓
Planner (analyzes & creates plan)
    ↓
Executor (executes subtasks one by one)
    ↓
Reporter (synthesizes final answer)
```
