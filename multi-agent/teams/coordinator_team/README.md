# Coordinator Team

Main orchestration Swarm team that coordinates all sub-agent teams.

## Structure

- **Planner Agent**: Analyzes queries and creates routing plans
- **Router Agent**: Routes sub-queries to appropriate teams using routing tools
- **Reporter Agent**: Synthesizes results from all teams into final answer

## Routing Tools

- `route_to_netsuite_team(query)` - Routes to NetSuite team
- `route_to_math_team(query)` - Routes to Math team

## Usage

This is the main entry point for all user queries:

```python
from teams.coordinator_team import coordinator_team

# Process user query
result = coordinator_team("Show top customers and calculate average revenue")
```

## Workflow

```
User Query
    ↓
Planner (analyzes & creates routing plan)
    ↓
Router (routes to NetSuite/Math teams, collects results)
    ↓
Reporter (synthesizes final answer)
```

## Multi-Team Coordination

The coordinator can handle queries that need multiple teams:

**Example:**
```
Query: "Get top 10 customers and calculate their average revenue"

Planner:
  ROUTING PLAN:
  - Sub-query 1: Get top 10 customers → NetSuite Team
  - Sub-query 2: Calculate average revenue → Math Team

Router:
  → Routes to NetSuite Team (gets customer data)
  → Routes to Math Team (calculates average)

Reporter:
  → Combines both results
  → Provides comprehensive answer
```
