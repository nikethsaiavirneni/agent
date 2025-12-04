# Multi-Agent Swarm Chat System

A modular multi-agent system using the Strands framework with nested Graph and Swarm patterns. The system routes user queries to specialized agent teams that collaborate autonomously to solve complex tasks.

## 🏗️ Architecture

```
                    Classifier
                   /     |     \
            (netsuite)(math)(unknown)
                /        |         \
        NetSuite     Math        Fallback
          Team       Team         Agent
            |          
    ┌───────┴────┐  
    │            │  
 Planner → Executor → Reporter
```

### **Pattern: Graph with Nested Swarms**

- **Outer Layer (Graph):** Deterministic routing via Classifier
- **Inner Layer (Swarms):** Autonomous team collaboration

## 📁 Project Structure

```
multi-agent/
├── agent.py                          # Main chat interface
├── url4.py                           # NetSuite query processor
├── prompt3.py                        # System prompts
├── .env                              # Environment variables
├── requirements.txt                  # Python dependencies
│
└── teams/                            # Swarm teams
    ├── __init__.py
    │
    ├── netsuite_team/                # NetSuite ERP team
    │   ├── __init__.py
    │   ├── team.py                   # Planner, Executor, Reporter
    │   └── README.md
    │
    └── math_team/                    # Math calculation team
        ├── __init__.py
        ├── team.py                   # Planner, Calculator, Explainer
        └── README.md
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file with:

```bash
# NetSuite Credentials
NETSUITE_ACCOUNT_ID=your_account_id
NETSUITE_CONSUMER_KEY=your_consumer_key
NETSUITE_CONSUMER_SECRET=your_consumer_secret
NETSUITE_TOKEN_ID=your_token_id
NETSUITE_TOKEN_SECRET=your_token_secret

# AWS Bedrock
BEDROCK_REGION=us-east-1
NETSUITE_KB_ID=your_kb_id
INFERENCE_PROFILE_ARN=arn:aws:bedrock:...
```

### 3. Run the Chat

```bash
python agent.py
```

## 💬 Usage Examples

### NetSuite Queries

**Simple:**
```
You: Show me 5 customers
```

**Medium Complexity:**
```
You: Compare Q1 vs Q2 sales for 2025
```

**Complex:**
```
You: Analyze top 20 customers by revenue in 2025, show their order counts, 
     average order value, and categorize by purchase frequency
```

### Math Queries

```
You: Calculate 25 * 48
You: What is the compound interest on $10,000 at 5% for 3 years?
```

### Other Queries (Rejected)

```
You: Tell me about movies
Agent: I apologize, but I can only help with NetSuite or math queries...
```

## 🎯 How It Works

### 1. Classifier Agent

Routes queries to appropriate team:
- `"netsuite"` → NetSuite Team
- `"math"` → Math Team
- `"unknown"` → Fallback Agent

### 2. NetSuite Team (Swarm)

**Planner Agent:**
- Analyzes query complexity
- Breaks down into subtasks (1 to 20+)
- Creates execution plan

**Executor Agent:**
- Executes subtasks one by one
- Uses `query_netsuite` tool (calls `url4.py`)
- Retrieves data from NetSuite API

**Reporter Agent:**
- Collects all subtask results
- Synthesizes comprehensive report
- Provides final answer

**Example Flow:**
```
Query: "Compare Q1 vs Q2 sales"

Planner:
  PLAN:
  - Subtask 1: Get Q1 2025 sales
  - Subtask 2: Get Q2 2025 sales
  - Subtask 3: Calculate difference

Executor:
  → Executes Subtask 1 (gets Q1 data)
  → Executes Subtask 2 (gets Q2 data)

Reporter:
  → Combines results
  → Provides comparison analysis
```

### 3. Math Team (Swarm)

**Planner Agent:**
- Analyzes math problem
- Breaks into calculation steps

**Calculator Agent:**
- Performs calculations using `calculator` tool
- Executes each step

**Explainer Agent:**
- Presents results clearly
- Explains methodology



## 🛠️ Key Features

### Dynamic Subtask Creation

The Planner creates exactly as many subtasks as needed:
- Simple query: 1 subtask
- Medium query: 3-7 subtasks
- Complex query: 10-20+ subtasks

**No artificial limits** - purely based on query requirements.

### Shared Context

All agents in a Swarm see:
- Original user query
- Plan from Planner
- Results from previous subtasks
- Available agents for collaboration

### Coordination Tools

**Handoff Tool** (auto-provided):
```python
handoff_to_agent(
    agent_name="NetSuiteExecutor",
    message="Execute Subtask 1",
    context={...}
)
```

**Custom Tools:**
- `query_netsuite` - NetSuite data retrieval
- `calculator` - Mathematical calculations

## 📊 NetSuite Integration

### Query Processing (`url4.py`)

1. **KB Retrieval** - Gets schema from AWS Bedrock KB
2. **Mandatory Fields** - Detects required fields via LLM
3. **SQL Generation** - Converts natural language to SuiteQL
4. **Query Execution** - Runs against NetSuite API
5. **URL Enrichment** - Adds clickable NetSuite URLs
6. **Summarization** - Generates business insights


## 🐛 Troubleshooting

### Import Errors

Make sure you're in the correct directory:
```bash
cd /path/to/multi-agent
python agent.py
```

### NetSuite API Errors

- Check `.env` credentials
- Verify NetSuite account access
- Ensure KB is synced

### Team Not Found

Ensure team folders have `__init__.py`:
```bash
teams/
├── __init__.py
├── netsuite_team/__init__.py
└── math_team/__init__.py
```

## 📚 Dependencies

- **strands-agents** - Multi-agent framework
- **strands-agents-tools** - Calculator and tools
- **boto3** - AWS SDK for Bedrock
- **requests** - HTTP client
- **requests-oauthlib** - OAuth1 authentication
- **python-dotenv** - Environment management
- **pandas** - Data analysis

