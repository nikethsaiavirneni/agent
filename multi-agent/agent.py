"""
Interactive Chat Interface for Multi-Agent System with Nested Swarms
Main Coordinator Swarm orchestrates all sub-agent teams

Architecture: Coordinator Team (Planner → Router → Reporter)
                     ↓ routes to ↓
              NetSuite Team OR Math Team (or both)
"""

import logging
from performance_tracker import tracker, track_swarm_execution

# Import the main coordinator team
from teams.coordinator_team import coordinator_team

# Configure logging
logging.getLogger("strands.multiagent").setLevel(logging.WARNING)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()]
)

# ============================================================================
# Interactive Chat Interface
# ============================================================================

class ChatInterface:
    """Interactive chat interface for the multi-agent system."""
    
    def __init__(self):
        self.coordinator = coordinator_team
        self.conversation_history = []
    
    def send_message(self, user_message: str) -> tuple[str, str]:
        """Send a message to the multi-agent system.
        
        Returns:
            Tuple of (response, performance_summary)
        """
        # Start tracking
        tracker.start_tracking()
        tracker.record_step("System", "Query received", user_message[:100])
        
        # Send to coordinator team with tracking
        result = track_swarm_execution(self.coordinator, user_message, "CoordinatorTeam")
        
        # Get response
        response = str(result)
        
        # End tracking and get summary
        tracker.end_tracking()
        performance_summary = tracker.get_summary()
        
        # Store in conversation history
        self.conversation_history.append({
            "user": user_message,
            "agent": "Coordinator Team",
            "response": response,
            "performance": performance_summary
        })
        
        return response, performance_summary
    
    def start_chat(self):
        """Start an interactive chat session."""
        print("\n" + "="*80)
        print("🤖 MULTI-AGENT SWARM CHAT SYSTEM")
        print("="*80)
        print("\nI can help you with:")
        print("  💼 NetSuite ERP queries (handled by specialist team)")
        print("  🔢 Mathematical calculations (handled by specialist team)")
        print("  🔄 Complex queries needing multiple teams")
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
                response, performance_summary = self.send_message(user_input)
                print(f"\nAgent: {response}\n")
                print(performance_summary)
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
