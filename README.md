# Multi-Agent Swarm Chat System

Production-ready multi-agent system with nested Swarm architecture, dual-layer optimization, and error recovery.

## 🏗️ Architecture

```
Coordinator Team (Main)
├─ Planner → Advisor → Router → Reporter
│
├─ NetSuite Team (ERP Data)
│  └─ Planner → Advisor → Executor ⇄ Helper → Reporter
│
└─ Math Team (Calculations)
   └─ Planner → Calculator → Explainer
```

**Key Features:**
- **Dual Optimization** - Coordinator (routing) + NetSuite (SQL)
- **Error Recovery** - ExecutorHelper breaks down failed queries
- **Anti-Hallucination** - Only reports actual data
- **Performance Tracking** - Complete execution visibility

## 📁 Structure

```
multi-agent/
├── agent.py                    # Main interface
├── performance_tracker.py      # Tracking system
└── teams/
    ├── coordinator_team/       # 4 agents + routing
    ├── netsuite_team/          # 5 agents + NetSuite tools
    └── math_team/              # 3 agents + calculator
```

## 🚀 Quick Start

### 1. Install
```bash
cd multi-agent
pip install -r requirements.txt
```

### 2. Configure `.env`
```bash
# NetSuite
NETSUITE_ACCOUNT_ID=your_account_id
NETSUITE_CONSUMER_KEY=your_key
NETSUITE_CONSUMER_SECRET=your_secret
NETSUITE_TOKEN_ID=your_token_id
NETSUITE_TOKEN_SECRET=your_token_secret

# AWS Bedrock
BEDROCK_REGION=us-east-1
NETSUITE_KB_ID=your_kb_id
INFERENCE_PROFILE_ARN=arn:aws:bedrock:...
```

### 3. Run
```bash
python agent.py
```

## 💬 Usage Examples

**Simple:**
```
You: Show me 5 customers
→ NetSuite Team handles it
```

**Multi-Team:**
```
You: Get top 5 customers and calculate average revenue
→ Coordinator routes to NetSuite + Math
```

**Complex with Error Recovery:**
```
You: Show Q1 2025 California orders >$50k pending payment
→ Query fails (timeout)
→ ExecutorHelper breaks into smaller queries
→ Retries successfully
```

## 🔧 Adding New Teams

1. Create `teams/new_team/` folder
2. Define agents in `team.py`
3. Export in `__init__.py`
4. Add routing tool in `coordinator_team/team.py`
5. Update Coordinator Advisor with team capabilities

## 📊 Agent Teams

### Coordinator Team
- **Planner** - Analyzes queries
- **Advisor** - Optimizes routing (knows all team capabilities)
- **Router** - Executes routing plan
- **Reporter** - Synthesizes results

### NetSuite Team
- **Planner** - Breaks down queries
- **Advisor** - Optimizes SQL (ORDER BY, LIMIT, aggregations)
- **Executor** - Runs queries
- **ExecutorHelper** - Analyzes errors, suggests recovery
- **Reporter** - Formats results

### Math Team
- **Planner** - Analyzes problems
- **Calculator** - Performs calculations
- **Explainer** - Explains results

## 🛡️ Error Recovery

**Types Handled:**
- SQL syntax errors → Alternative queries
- Timeouts → Break into smaller queries
- Permission errors → Alternative approaches
- Data not found → Verify filters
- Complex failures → Step-by-step decomposition

## 📈 Performance Tracking

Every query shows:
- Individual agent execution times
- Team-level performance
- Nested execution hierarchy
- Min/Max/Avg times

## 🐛 Troubleshooting

**Import Errors:**
```bash
# Run from multi-agent directory
cd /path/to/multi-agent
python agent.py
```

**NetSuite API Errors:**
- Check `.env` credentials
- Verify account access
- Ensure KB is synced

## 📚 Dependencies

- strands-agents - Multi-agent framework
- boto3 - AWS Bedrock
- requests - HTTP client
- python-dotenv - Environment management

---

**Built with Strands Multi-Agent Framework**
