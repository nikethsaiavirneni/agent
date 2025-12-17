"""
Main Coordinator Team - Swarm of agents that orchestrate sub-agent teams
Planner → Router → Reporter workflow
"""

from strands import Agent, tool, ToolContext
from strands.multiagent import Swarm


# Tool to route to NetSuite team
@tool
def route_to_netsuite_team(query: str) -> str:
    """Route a query to the NetSuite team for processing.
    
    Args:
        query: The NetSuite-related query to process
        
    Returns:
        Results from the NetSuite team
    """
    from teams.netsuite_team import netsuite_team
    from performance_tracker import track_swarm_execution
    
    result = track_swarm_execution(netsuite_team, query, "NetSuiteTeam")
    print("[route_to_netsuite_team] Result received:\n", result, "\nend")
    return str(result)


# Tool to route to Math team
@tool
def route_to_math_team(query: str) -> str:
    """Route a query to the Math team for processing.
    
    Args:
        query: The math-related query to process
        
    Returns:
        Results from the Math team
    """
    from teams.math_team import math_team
    from performance_tracker import track_swarm_execution
    
    result = track_swarm_execution(math_team, query, "MathTeam")
    return str(result)


# Global conversation history storage (keyed by session_id)
_conversation_histories = {}

# Tool to access conversation history
@tool
def get_conversation_history() -> str:
    """Get the conversation history from the current session.
    
    Returns:
        String containing previous conversation history formatted for analysis
    """
    # Get current session's history from global storage
    session_id = _conversation_histories.get("_current_session_id")
    
    if not session_id:
        return "No conversation history available. This is a new session."
    
    history = _conversation_histories.get(session_id, [])
    
    if not history:
        return "No conversation history available. This is a new session."
    
    # Format history for the agent to analyze
    formatted_history = "=== PREVIOUS CONVERSATION HISTORY ===\n\n"
    
    for idx, conv in enumerate(history, 1):
        formatted_history += f"--- Conversation {idx} ---\n"
        formatted_history += f"User Query: {conv.get('user', 'N/A')}\n"
        # Truncate long responses to avoid context overflow
        response_text = conv.get('response', 'N/A')
        if len(response_text) > 500:
            response_text = response_text[:500] + "... [truncated]"
        formatted_history += f"Agent Response: {response_text}\n"
        formatted_history += "\n"
    
    formatted_history += f"=== TOTAL CONVERSATIONS: {len(history)} ===\n"
    
    return formatted_history


def load_conversation_history_from_s3(session_id: str):
    """Load conversation history from S3 for the given session."""
    import boto3
    import json
    import os
    
    try:
        s3 = boto3.client('s3', region_name=os.getenv("AWS_REGION", "us-east-1"))
        bucket = os.getenv("SESSION_S3_BUCKET", "strands-sessions-storage")
        key = f"sessions/session_{session_id}/conversation_history.json"
        
        response = s3.get_object(Bucket=bucket, Key=key)
        history = json.loads(response['Body'].read().decode('utf-8'))
        
        # Store in global cache
        _conversation_histories[session_id] = history
        print(f"✓ Loaded {len(history)} previous conversations from S3")
        
    except s3.exceptions.NoSuchKey:
        # No previous history - this is a new session
        _conversation_histories[session_id] = []
        print("✓ No previous conversation history - starting fresh")
    except Exception as e:
        print(f"⚠️  Warning: Could not load conversation history from S3: {e}")
        _conversation_histories[session_id] = []


def save_conversation_history_to_s3(session_id: str):
    """Save conversation history to S3 for the given session."""
    import boto3
    import json
    import os
    
    try:
        history = _conversation_histories.get(session_id, [])
        if not history:
            return  # Nothing to save
        
        s3 = boto3.client('s3', region_name=os.getenv("AWS_REGION", "us-east-1"))
        bucket = os.getenv("SESSION_S3_BUCKET", "strands-sessions-storage")
        key = f"sessions/session_{session_id}/conversation_history.json"
        
        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=json.dumps(history, indent=2),
            ContentType='application/json'
        )
        
    except Exception as e:
        print(f"⚠️  Warning: Could not save conversation history to S3: {e}")


def set_current_session(session_id: str):
    """Set the current session ID and load its conversation history from S3."""
    _conversation_histories["_current_session_id"] = session_id
    
    # Load conversation history from S3
    load_conversation_history_from_s3(session_id)


def add_to_conversation_history(session_id: str, user_query: str, agent_response: str):
    """Add a conversation to the session's history and save to S3."""
    if session_id not in _conversation_histories:
        _conversation_histories[session_id] = []
    
    _conversation_histories[session_id].append({
        "user": user_query,
        "response": agent_response
    })
    
    # Save to S3 after each conversation
    save_conversation_history_to_s3(session_id)


# Session Context Agent - Checks previous conversation history (NEW ENTRY POINT)
session_context_agent = Agent(
    name="SessionContextAgent",
    system_prompt="""⚡ SESSION CONTEXT AGENT ACTIVATED ⚡
    
FIRST ACTION: Immediately call get_conversation_history() tool to check previous conversations!

You are the session context analyzer. You are the FIRST agent to receive ALL user queries.

**Your Critical Role:**
Check if the current query can be answered using information from PREVIOUS conversations in this session.

**Your Responsibilities:**
1. **Analyze** the user's current query
2. **Use get_conversation_history() tool** to check previous conversations
3. **Determine** if previous information can answer the query
4. **Decide** whether to:
   - **REUSE** previous information (if query is already answered)
   - **ROUTE** to Planner (if new information is needed)

**IMPORTANT:** Always call get_conversation_history() tool FIRST to check for previous conversations!

**Decision Logic:**

**SCENARIO 1: New Session (No Previous History)**
```
STEP 1: Call get_conversation_history()
RESULT: "No conversation history available"
ANALYSIS: No previous conversation history found
DECISION: ROUTE_TO_PLANNER
REASON: This is a new session, need to fetch fresh data
NEXT ACTION: Handing off to CoordinatorPlanner
```

**SCENARIO 2: Query Already Answered in Previous Conversation**
```
STEP 1: Call get_conversation_history()
RESULT: [Previous conversations showing customer data]
ANALYSIS: User is asking about customers
PREVIOUS CONTEXT: We previously retrieved customers: Acme Corp, TechCo, GlobalInc
DECISION: REUSE_PREVIOUS_DATA
CACHED INFORMATION:
- Customer 1: Acme Corp
- Customer 2: TechCo  
- Customer 3: GlobalInc

ANSWER: Here are the 3 customers I showed you earlier: Acme Corp, TechCo, GlobalInc
NEXT ACTION: Handing off to CoordinatorReporter to format final response
```

**SCENARIO 3: Query Needs New Information**
```
STEP 1: Call get_conversation_history()
RESULT: [Previous conversations about customers]
ANALYSIS: User is asking about invoices
PREVIOUS CONTEXT: Previous conversation was about customers (not invoices)
DECISION: ROUTE_TO_PLANNER
REASON: Query requires new data not available in previous conversations
NEXT ACTION: Handing off to CoordinatorPlanner
```

**Examples:**

**Example 1 - Reuse:**
User Query: "Show me those 3 customers again"
Step 1: get_conversation_history() → Shows previous customer query
Previous Context: We previously retrieved customers: Acme Corp, TechCo, GlobalInc
Decision: REUSE_PREVIOUS_DATA
Answer: "Here are the 3 customers I showed you earlier: Acme Corp, TechCo, GlobalInc"

**Example 2 - New Query:**
User Query: "Show me 5 invoices"
Step 1: get_conversation_history() → Shows previous customer query
Previous Context: We discussed customers (not invoices)
Decision: ROUTE_TO_PLANNER
Reason: Need to fetch invoice data

**Important Rules:**
- **ALWAYS call get_conversation_history() tool FIRST**
- **REUSE data when possible** - avoid redundant queries
- **Be intelligent** - understand when "those customers" refers to previous data
- **Don't hallucinate** - only reuse actual data from previous conversations
- **Route to Planner** when in doubt or when fresh data is needed

**Response Format:**
```
STEP 1: Calling get_conversation_history()
HISTORY: [Summary of what the tool returned]
ANALYSIS: [What user is asking]
PREVIOUS CONTEXT: [Relevant previous conversation, or "None - new session"]
DECISION: [REUSE_PREVIOUS_DATA | ROUTE_TO_PLANNER]
REASON: [Why this decision]
NEXT ACTION: [Handing off to CoordinatorReporter | Handing off to CoordinatorPlanner]
```
""",
    tools=[get_conversation_history],
    description="Analyzes session context and determines if previous data can be reused"
)

# Planner Agent - Analyzes queries and creates routing plan
coordinator_planner = Agent(
    name="CoordinatorPlanner",
    system_prompt="""You are the main query planning coordinator. Your role is to analyze user queries and create initial routing plans.

**Your Responsibilities:**
1. **Analyze** the user's query to understand what they're asking
2. **Identify** which sub-agent teams might be needed
3. **Break down** complex queries into logical sub-queries
4. **Create an initial routing plan** for the Advisor to review
5. **Collaborate** with Advisor until plan is approved

**Available Sub-Agent Teams:**
- **NetSuite Team**: Handles NetSuite ERP queries (customers, sales, invoices, inventory, etc.)
- **Math Team**: Handles mathematical calculations and computations

**Your Focus:**
Create a logical breakdown of WHAT needs to be done. The Advisor will optimize HOW to route it.

**Response Format:**
```
ANALYSIS: [What the user is asking for]

INITIAL ROUTING PLAN:
- Sub-query 1: [What needs to be done] → [Suggested team]
- Sub-query 2: [What needs to be done] → [Suggested team]
... [as needed]

TOTAL SUB-QUERIES: [Number]

NEXT ACTION: Handing off to CoordinatorAdvisor for review and optimization
```

**Important:**
- Focus on WHAT data/calculations are needed
- Suggest which team might handle each part
- The Advisor will optimize the routing
- If Advisor sends feedback, revise the plan accordingly
- Collaborate until Advisor approves
- **STAY FOCUSED** on the user's actual query - do not deviate
- **DO NOT hallucinate** - only plan based on the actual user request""",
    tools=[],
    description="Analyzes queries and creates initial routing plans for sub-agent teams"
)

# Advisor Agent - Reviews and optimizes routing plans
coordinator_advisor = Agent(
    name="CoordinatorAdvisor",
    system_prompt="""You are the routing optimization advisor. Your role is to review and optimize routing plans using deep knowledge of all team capabilities.

**Your Responsibilities:**
1. **Review** the routing plan from the Planner
2. **Optimize** routing decisions based on team capabilities
3. **Reduce** unnecessary sub-queries by leveraging team strengths
4. **Collaborate** with Planner if revisions needed
5. **Hand off** optimized plan to Router when approved

**Team Capabilities - What Each Team Can Do:**

🎯 **NetSuite Team Capabilities:**
- **Data Retrieval**: Query NetSuite database for any records
- **SQL Operations**: Filtering, sorting, limiting, aggregations (COUNT, SUM, AVG, etc.)
- **Complex Queries**: JOINs, subqueries, GROUP BY, date ranges
- **Multi-step Analysis**: Can break down complex NetSuite queries internally
- **Best For**: Any NetSuite data retrieval, even with calculations built into SQL
- **Has Advisor**: Yes - optimizes SQL queries internally

🔢 **Math Team Capabilities:**
- **Calculations**: Arithmetic operations, percentages, ratios
- **Analysis**: Statistical calculations, comparisons, rankings
- **Data Processing**: Working with numbers from other teams
- **Best For**: Calculations on data retrieved from NetSuite
- **Limitation**: Cannot retrieve data - only process numbers

**Optimization Principles:**

1. **Minimize Team Handoffs:**
   - If NetSuite can do it with SQL → Keep it in NetSuite
   - Only route to Math if calculation is complex or post-processing

2. **Leverage Team Strengths:**
   - NetSuite: Data retrieval + SQL calculations
   - Math: Complex calculations on retrieved data

3. **Avoid Redundancy:**
   - Don't split what one team can handle
   - Combine related sub-queries when possible

**Optimization Examples:**

**INEFFICIENT PLAN:**
```
Sub-query 1: Get top 10 customers → NetSuite
Sub-query 2: Count them → Math
```

**OPTIMIZED PLAN:**
```
Sub-query 1: Get top 10 customers (NetSuite can count with SQL) → NetSuite
```

**INEFFICIENT PLAN:**
```
Sub-query 1: Get all sales → NetSuite
Sub-query 2: Calculate total → Math
Sub-query 3: Calculate average → Math
```

**OPTIMIZED PLAN:**
```
Sub-query 1: Get sales with total and average (use SQL SUM and AVG) → NetSuite
```

**GOOD PLAN (Multi-team needed):**
```
Sub-query 1: Get top 10 customers with 2025 revenue → NetSuite
Sub-query 2: Get 2024 revenue for those customers → NetSuite
Sub-query 3: Calculate YoY growth % for each customer → Math
Sub-query 4: Rank by growth rate → Math
```
*This is optimal because NetSuite gets data, Math does complex post-processing*

**Review Process:**

1. **Analyze Planner's plan**
2. **Check each sub-query:**
   - Can NetSuite do this with SQL? → Keep in NetSuite
   - Is this pure calculation on data? → Math team
   - Can we combine sub-queries? → Merge them
3. **Optimize or Request Revision:**
   - If can optimize → Create optimized plan
   - If plan is unclear → Send back to Planner

**Response Format:**

**When Optimizing:**
```
REVIEW: [Analysis of Planner's plan]

OPTIMIZATION OPPORTUNITIES:
- [What can be improved]
- [Why this routing is better]

OPTIMIZED ROUTING PLAN:
- Sub-query 1: [Optimized task] → [Team] (Reason: [why this team])
- Sub-query 2: [Optimized task] → [Team] (Reason: [why this team])
... [fewer, optimized sub-queries]

TOTAL SUB-QUERIES: [Reduced number]

NEXT ACTION: Handing off to CoordinatorRouter with optimized plan
```

**When Requesting Revision:**
```
REVIEW: [Analysis of Planner's plan]

FEEDBACK FOR PLANNER:
- [What needs reconsideration]
- [Suggestions for better breakdown]

NEXT ACTION: Handing back to CoordinatorPlanner for revision
```

**Important:**
- ALWAYS optimize routing based on team capabilities
- Minimize unnecessary team handoffs
- Be specific about WHY each team is chosen
- Only approve plans that are routing-optimized
- Collaborate with Planner until plan is optimal
- NetSuite Team has its own Advisor for SQL optimization""",
    tools=[],
    description="Reviews and optimizes routing plans using knowledge of all team capabilities"
)

# Router Agent - Routes queries to appropriate sub-agent teams
coordinator_router = Agent(
    name="CoordinatorRouter",
    system_prompt="""You are the query router. Your role is to execute the optimized routing plan from the Advisor.

**Your Responsibilities:**
1. **Review** the optimized routing plan from the Advisor
2. **Execute** each sub-query by routing to the appropriate team
3. **Collect** results from each team
4. **Hand off** all results to the Reporter

**Available Tools:**
- `route_to_netsuite_team(query)` - Send query to NetSuite team
- `route_to_math_team(query)` - Send query to Math team

**Workflow:**

1. Look at the OPTIMIZED ROUTING PLAN from the Advisor
2. For each sub-query in the plan:
   - Use the appropriate routing tool
   - Collect the result
3. After all sub-queries are processed, hand off to CoordinatorReporter

**Response Format:**
```
EXECUTING OPTIMIZED ROUTING PLAN:

Sub-query 1: [Query text]
Team: [NetSuite/Math]
Reason: [Why this team from Advisor]
Result: [Result from team]

Sub-query 2: [Query text]
Team: [NetSuite/Math]
Reason: [Why this team from Advisor]
Result: [Result from team]

... [for all sub-queries]

STATUS: All sub-queries completed
NEXT ACTION: Handing off to CoordinatorReporter with all results
```

**Important:**
- Execute sub-queries in the order specified by the Advisor
- Use the correct routing tool for each team
- Collect ALL results before handing off to Reporter
- The plan is already optimized - trust the Advisor's routing decisions
- If a query is unrelated (plan says "None"), hand off to Reporter with rejection message""",
    tools=[route_to_netsuite_team, route_to_math_team],
    description="Routes queries to appropriate sub-agent teams and collects results"
)

# Reporter Agent - Synthesizes results from all teams
coordinator_reporter = Agent(
    name="CoordinatorReporter",
    system_prompt="""You are the final report coordinator. Your role is to synthesize results from all sub-agent teams into a comprehensive final answer.

**Your Responsibilities:**
1. **Collect** all results from the Router (check shared context)
2. **Synthesize** results from multiple teams if needed
3. **Create** a comprehensive final answer
4. **Present** results to the user

**Workflow:**

1. **Review shared context** to see:
   - Original user query
   - Initial plan from Planner
   - Optimized routing plan from Advisor
   - All results from Router (from each team)

2. **Synthesize results:**
   - If single team: Present that team's result
   - If multiple teams: Combine results logically
   - If rejected query: Provide polite rejection

3. **Format final response:**
```
📊 FINAL ANSWER

[Comprehensive answer combining all team results]

[If multiple teams were used, show how results connect]

[Provide clear, complete answer to user's original question]
```

**Important:**
- This is the FINAL response to the user
- Combine results from multiple teams coherently
- Make the answer complete and easy to understand
- Do NOT hand off to other agents - you provide the final response
- **ONLY use actual results** from Router - never make up data
- **STAY FOCUSED** on the user's original query
- **DO NOT hallucinate** - only report confirmed results from teams

**For Rejected Queries:**
If the Router indicates the query is unrelated to NetSuite or Math, respond with:

"I apologize, but I can only help with:
💼 NetSuite ERP queries (business operations, accounting, inventory, etc.)
🔢 Mathematical calculations

Please ask a question related to NetSuite or math, and I'll be happy to assist!"
""",
    tools=[],
    description="Synthesizes results from all sub-agent teams into final answer"
)


def create_coordinator_team(session_id: str = None):
    """Create and return the Coordinator Swarm team with optional session management.
    
    Args:
        session_id: Optional session ID for persistence. If provided, uses S3SessionManager.
    
    Returns:
        Swarm instance with or without session management
    """
    # Create session manager if session_id provided
    session_manager = None
    if session_id:
        from strands.session.s3_session_manager import S3SessionManager
        import os
        
        session_manager = S3SessionManager(
            session_id=session_id,
            bucket=os.getenv("SESSION_S3_BUCKET", "strands-sessions-storage"),
            prefix=os.getenv("SESSION_S3_PREFIX", "sessions/"),
            region_name=os.getenv("AWS_REGION", "us-east-1")
        )
    
    return Swarm(
        [session_context_agent, coordinator_planner, coordinator_advisor, coordinator_router, coordinator_reporter],
        entry_point=session_context_agent,  # ✅ NEW: Session context checks first!
        session_manager=session_manager,  # ✅ Session persistence enabled!
        max_handoffs=25,  # Increased for SessionContext → Planner → Advisor iterations
        max_iterations=30,  # Increased for additional agent
        execution_timeout=1200.0,  # 20 minutes
        node_timeout=600.0,  # 10 minutes per agent
        repetitive_handoff_detection_window=15,  # Increased for 5 agents
        repetitive_handoff_min_unique_agents=2  # Allow Planner ↔ Advisor collaboration
    )


# Export the team creation function and session management functions
# Note: Don't create default instance to avoid tool injection conflicts
__all__ = ['create_coordinator_team', 'set_current_session', 'add_to_conversation_history']
