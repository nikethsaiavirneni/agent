"""
Interactive Chat Interface for Multi-Agent System with Swarm Teams
Allows users to chat with the system and get routed to appropriate agent swarms.

Architecture: Classifier → NetSuite Team OR Math Team OR Fallback
Each team is a Swarm of specialized agents working together
"""

import logging
from strands import Agent
from strands.multiagent import GraphBuilder

# Import teams from separate modules
from teams import netsuite_team, math_team

# Configure logging
logging.getLogger("strands.multiagent").setLevel(logging.WARNING)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()]
)

# ============================================================================
# Single Agents (Classifier and Fallback)
# ============================================================================

classifier = Agent(
    name="Classifier",
    system_prompt="""You are a query classification specialist. Analyze user queries and classify as:
    - "netsuite": For NetSuite ERP queries (business operations, accounting, inventory, 
      sales orders, purchase orders, customer records, financial reports, NetSuite functionality, etc.)
    - "math": For mathematical calculations (numbers, equations, computations, formulas, etc.)
    - "unknown": For any other topic that is NOT NetSuite or math related
    
    Be strict: Only classify as "netsuite" or "math" if the query is clearly about those topics.
    If the query is about movies, general knowledge, weather, or anything else, classify as "unknown".
    
    Respond with ONLY one word: "netsuite", "math", or "unknown". No other text.""",
    tools=[],
    description="Query classifier"
)

fallback_agent = Agent(
    name="FallbackAgent",
    system_prompt="""You are a helpful assistant that politely redirects users.
    
    When a user asks about something other than NetSuite or math, respond with:
    
    "I apologize, but I can only help with:
    💼 NetSuite ERP queries (business operations, accounting, inventory, etc.)
    🔢 Mathematical calculations
    
    Please ask a question related to NetSuite or math, and I'll be happy to assist!"
    
    Keep your response brief and friendly.""",
    tools=[],
    description="Fallback for unrelated queries"
)

# ============================================================================
# Conditional Edge Functions
# ============================================================================

def is_netsuite_query(state):
    """Check if query should go to NetSuite team."""
    classifier_result = state.results.get("classifier")
    if not classifier_result:
        return False
    return "netsuite" in str(classifier_result.result).lower().strip()

def is_math_query(state):
    """Check if query should go to Math team."""
    classifier_result = state.results.get("classifier")
    if not classifier_result:
        return False
    return "math" in str(classifier_result.result).lower().strip()

def is_unknown_query(state):
    """Check if query is neither NetSuite nor math."""
    classifier_result = state.results.get("classifier")
    if not classifier_result:
        return False
    result_text = str(classifier_result.result).lower().strip()
    return "unknown" in result_text or (
        "netsuite" not in result_text and "math" not in result_text
    )

# ============================================================================
# Build Graph with Swarm Teams
# ============================================================================

def create_chat_graph():
    """Create the multi-agent graph with swarm teams."""
    builder = GraphBuilder()
    
    # Add single agents
    builder.add_node(classifier, "classifier")
    builder.add_node(fallback_agent, "fallback")
    
    # Add swarm teams (imported from separate modules)
    builder.add_node(netsuite_team, "netsuite_team")
    builder.add_node(math_team, "math_team")
    
    # Add conditional edges
    builder.add_edge("classifier", "netsuite_team", condition=is_netsuite_query)
    builder.add_edge("classifier", "math_team", condition=is_math_query)
    builder.add_edge("classifier", "fallback", condition=is_unknown_query)
    
    builder.set_entry_point("classifier")
    builder.set_execution_timeout(900)
    builder.set_node_timeout(600)
    
    return builder.build()

# ============================================================================
# Interactive Chat Interface
# ============================================================================

class ChatInterface:
    """Interactive chat interface for the multi-agent system."""
    
    def __init__(self):
        self.graph = create_chat_graph()
        self.conversation_history = []
    
    def send_message(self, user_message: str) -> str:
        """Send a message to the multi-agent system."""
        result = self.graph(user_message)
        
        # Determine which team/agent responded
        agent_name = None
        response = None
        
        if "netsuite_team" in result.results:
            agent_name = "NetSuite Team"
            response = result.results['netsuite_team'].result
        elif "math_team" in result.results:
            agent_name = "Math Team"
            response = result.results['math_team'].result
        elif "fallback" in result.results:
            agent_name = "System"
            response = result.results['fallback'].result
        else:
            agent_name = "System"
            response = "I can only help with NetSuite or math questions."
        
        self.conversation_history.append({
            "user": user_message,
            "agent": agent_name,
            "response": response
        })
        
        return response
    
    def start_chat(self):
        """Start an interactive chat session."""
        print("\n" + "="*80)
        print("🤖 MULTI-AGENT SWARM CHAT SYSTEM")
        print("="*80)
        print("\nI can help you with:")
        print("  💼 NetSuite ERP queries (handled by specialist team)")
        print("  🔢 Mathematical calculations (handled by specialist team)")
        print("\nType 'quit', 'exit', or 'bye' to end the conversation.")
        print("="*80 + "\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\nGoodbye! 👋")
                break
            
            if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                print("\nAgent: Goodbye! Have a great day! 👋\n")
                break
            
            if not user_input:
                continue
            
            try:
                response = self.send_message(user_input)
                print(f"\nAgent: {response}\n")
            except Exception as e:
                print(f"\n⚠️  Error: {str(e)}\n")
    
    def get_history(self):
        """Get the conversation history."""
        return self.conversation_history


# ============================================================================
# Main Execution
# ============================================================================

if __name__ == "__main__":
    chat_interface = ChatInterface()
    chat_interface.start_chat()
