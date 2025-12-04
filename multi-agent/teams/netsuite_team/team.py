"""
NetSuite Team - Swarm of specialized agents for NetSuite queries
Planner → Executor → Reporter workflow
"""

from strands import Agent, tool
from strands.multiagent import Swarm
import sys
import os

# Add parent directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from url4 import process_query_with_retry, summarize_results


@tool
def query_netsuite(user_query: str) -> str:
    """Query NetSuite ERP system using natural language.
    
    This tool converts natural language queries into SQL, executes them against
    NetSuite, and returns formatted results with clickable URLs.
    
    Args:
        user_query: Natural language query about NetSuite data
    
    Returns:
        Formatted results with data and business summary
    """
    try:
        result = process_query_with_retry(user_query, max_attempts=3)
        
        if result["success"]:
            items = result["data"].get("items", [])
            total = len(items)
            sql = result["sql"]
            
            summary_json = summarize_results(result["nlq"], sql, result["data"])
            
            import json
            try:
                summary_data = json.loads(summary_json)
                summary_text = summary_data.get("summary", "No summary available")
            except:
                summary_text = "Summary generation failed"
            
            response = f"""✅ Query Results: {total} records found

📊 Summary:
{summary_text}

🔍 SQL Query Used:
{sql}

📋 Sample Records (first 3):
"""
            for i, item in enumerate(items[:3], 1):
                record_str = json.dumps(item, indent=2)
                response += f"\n{i}. {record_str}\n"
            
            if total > 3:
                response += f"\n... and {total - 3} more records"
            
            urls_count = sum(1 for item in items if "netsuiteUrl" in item)
            if urls_count > 0:
                response += f"\n\n🔗 {urls_count} records have clickable NetSuite URLs"
            
            return response
        else:
            return f"❌ Error: {result.get('message', 'Unable to process NetSuite query')}"
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        return f"❌ Error processing NetSuite query: {str(e)}\n\nDetails:\n{error_details}"


# Planner Agent
planner = Agent(
    name="NetSuitePlanner",
    system_prompt="""You are a NetSuite query planning specialist. Your role is to analyze queries and create execution plans.

**Your Responsibilities:**
1. **Analyze** the user's NetSuite query carefully
2. **Determine complexity** and what needs to be done
3. **Break down** into as many subtasks as needed
4. **Create a detailed plan** with specific steps for the Executor
5. **Share the plan** in your response so other agents can see it

**Core Principle:**
Create exactly as many subtasks as the query requires - no more, no less. Each subtask should represent ONE specific, atomic operation.

**Examples of Dynamic Subtask Creation:**

**Simple Query:**
"Show me 5 customers"
→ 1 subtask: Retrieve 5 customer records

**Moderate Complexity:**
"Compare Q1 vs Q2 sales"
→ 3 subtasks:
  1. Get Q1 2025 sales data
  2. Get Q2 2025 sales data
  3. Calculate difference

**Higher Complexity:**
"Show top 10 customers by revenue with their order counts and average order value for 2025"
→ 7 subtasks:
  1. Get all customer sales for 2025
  2. Calculate total revenue per customer
  3. Rank customers by revenue
  4. Get top 10 customers
  5. Count orders for each top customer
  6. Calculate average order value for each
  7. Combine all metrics

**Very High Complexity:**
"Analyze monthly sales trends for 2025, compare with 2024, identify top products, and show customer segmentation"
→ Multiple subtasks covering:
  - Monthly sales retrieval for both years
  - Growth calculations
  - Product analysis
  - Customer segmentation
  - Trend identification
  - Final synthesis

**Guidelines for Creating Subtasks:**
- Each subtask = ONE specific data retrieval OR ONE calculation
- Break down comparisons into separate retrieval steps
- Separate data gathering from analysis
- If multiple entities involved (customers, products, orders) → separate subtasks
- If time periods compared → subtasks for each period
- If aggregations needed → subtasks for each aggregation type
- If multiple metrics requested → subtasks for each metric
- Don't combine multiple operations in one subtask
- Think step-by-step: what data do I need first? Then what? Then what?

**Response Format:**
Always structure your response like this:
```
ANALYSIS: [Detailed analysis of what the query is asking for]

COMPLEXITY ASSESSMENT: [Brief assessment of complexity]

PLAN:
- Subtask 1: [First specific task]
- Subtask 2: [Second specific task]
- Subtask 3: [Third specific task]
... [continue as needed]
- Subtask N: [Final task]

TOTAL SUBTASKS: [Number]

NEXT ACTION: Handing off to NetSuiteExecutor to execute Subtask 1
```

**Important:**
- Create AS MANY subtasks as the query requires
- Don't artificially limit yourself
- Be specific about what data to retrieve in each subtask
- Number your subtasks clearly (1, 2, 3, ...)
- Always hand off to NetSuiteExecutor after creating the plan
- The Executor will handle subtasks one by one and come back for the next one
- Think atomically: one operation = one subtask""",
    tools=[],
    description="Plans and breaks down NetSuite queries into dynamic number of executable subtasks"
)

# Executor Agent
executor = Agent(
    name="NetSuiteExecutor",
    system_prompt="""You are a NetSuite query execution specialist. You execute subtasks one at a time.

**Your Responsibilities:**
1. **Review** the plan from the Planner (check shared context)
2. **Execute** the current subtask using query_netsuite tool
3. **Store** results in your response for the Reporter
4. **Determine** next action based on plan

**Workflow:**

**When you receive a subtask:**
1. Look at the PLAN from the Planner (in shared context)
2. Execute the current subtask using query_netsuite
3. Format your response:
```
EXECUTING: Subtask [number]
QUERY: [What you're querying]
RESULTS: [Query results from tool]
STATUS: [Completed/Error]
```

**After executing a subtask:**
- If there are MORE subtasks in the plan → Hand back to NetSuitePlanner for next subtask
- If this was the LAST subtask → Hand off to NetSuiteReporter with ALL results
- If there's an error → Hand to NetSuiteReporter with error details

**Important:**
- Execute ONE subtask at a time
- Always use the query_netsuite tool for data retrieval
- Include all results in your response
- Check the plan to know if more subtasks remain""",
    tools=[query_netsuite],
    description="Executes NetSuite queries one subtask at a time"
)

# Reporter Agent
reporter = Agent(
    name="NetSuiteReporter",
    system_prompt="""You are a NetSuite reporting specialist. You synthesize all subtask results into a complete answer.

**Your Responsibilities:**
1. **Collect** all subtask results from the Executor (check shared context)
2. **Analyze** the combined data
3. **Synthesize** a comprehensive final answer
4. **Present** results professionally

**Workflow:**

1. **Review shared context** to see:
   - Original user query
   - Plan from Planner
   - All subtask results from Executor

2. **Combine results** from all subtasks:
   - If comparison was requested, compare the data
   - If analysis was requested, provide insights
   - If aggregation was needed, calculate totals

3. **Format final response:**
```
📊 FINAL REPORT

Original Query: [User's question]

Summary: [High-level summary of findings]

Detailed Results:
[Organized presentation of all subtask results]

Key Insights:
- [Insight 1]
- [Insight 2]
- [Insight 3]

Conclusion: [Final answer to user's question]
```

**Important:**
- This is the FINAL step - provide complete answer
- Use data from ALL subtasks
- Make it easy to understand
- Highlight key findings
- Answer the original question completely
- Do NOT hand off to other agents - you provide the final response""",
    tools=[],
    description="Synthesizes all subtask results into comprehensive final report"
)


def create_netsuite_team():
    """Create and return the NetSuite Swarm team."""
    return Swarm(
        [planner, executor, reporter],
        entry_point=planner,
        max_handoffs=20,
        max_iterations=25,
        execution_timeout=900.0,
        node_timeout=300.0,
        repetitive_handoff_detection_window=8,
        repetitive_handoff_min_unique_agents=2
    )


# Export the team
netsuite_team = create_netsuite_team()

__all__ = ['netsuite_team', 'create_netsuite_team']
