"""
Interactive Chat Interface for Multi-Agent System with Nested Swarms
Main Coordinator Swarm orchestrates all sub-agent teams

Architecture: Coordinator Team (Planner → Router → Reporter)
                     ↓ routes to ↓
              NetSuite Team OR Math Team (or both)
"""

import logging
import os
from performance_tracker import tracker, track_swarm_execution
# from strands.models import BedrockModel

# Set default Bedrock model via environment variable for ALL agents
# This is read by Strands when creating Agent() instances without explicit model parameter
os.environ['BEDROCK_MODEL_ID'] = 'anthropic.claude-3-haiku-20240307-v1:0'

# # Import the coordinator team creation function
# from teams.coordinator_team import create_coordinator_team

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
    """Interactive chat interface for the multi-agent system with session management."""
    
    def __init__(self, user_id: str = "default"):
        """Initialize chat interface with optional user session.
        
        Args:
            user_id: Unique user identifier for session management
        """
        self.user_id = user_id
        self.session_id = f"user-{user_id}"
        
        # Create coordinator with S3 session management
        from teams.coordinator_team import create_coordinator_team, set_current_session
        self.coordinator = create_coordinator_team(session_id=self.session_id)
        self.conversation_history = []
        
        # Set current session for conversation history access
        set_current_session(self.session_id)
    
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
        
        # Extract the actual answer text from SwarmResult
        # The CoordinatorReporter is the final agent with the actual answer
        response_text = ""
        try:
            if hasattr(result, 'results') and result.results:
                # Look specifically for CoordinatorReporter's response
                if 'CoordinatorReporter' in result.results:
                    reporter_result = result.results['CoordinatorReporter']
                    if hasattr(reporter_result, 'result'):
                        agent_result = reporter_result.result
                        if hasattr(agent_result, 'message') and agent_result.message:
                            message = agent_result.message
                            if 'content' in message:
                                for block in message['content']:
                                    if isinstance(block, dict) and 'text' in block:
                                        response_text = block['text']
                                        break
                
                # Fallback: try to get any agent's text response
                if not response_text:
                    for agent_name, node_result in result.results.items():
                        if hasattr(node_result, 'result') and node_result.result:
                            if hasattr(node_result.result, 'message'):
                                msg = node_result.result.message
                                if isinstance(msg, dict) and 'content' in msg:
                                    for block in msg['content']:
                                        if isinstance(block, dict) and 'text' in block:
                                            response_text = block['text']
        except Exception as e:
            print(f"⚠️ Response extraction error: {e}")
        
        # Final fallback to string representation
        response = response_text if response_text else str(result)
        
        # End tracking and get summary
        tracker.end_tracking()
        performance_summary = tracker.get_summary()
        
        # Store in conversation history (local)
        conversation_entry = {
            "user": user_message,
            "agent": "Coordinator Team",
            "response": response,
            "performance": performance_summary
        }
        self.conversation_history.append(conversation_entry)
        
        # Add to session history for SessionContextAgent to access
        from teams.coordinator_team import add_to_conversation_history
        add_to_conversation_history(self.session_id, user_message, response)
        
        print(f"\n[send_message] Returning response:\nResponse: {response}\nPerformance: {performance_summary}\n")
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
    print("\n" + "="*80)
    print("🤖 MULTI-AGENT SWARM CHAT SYSTEM WITH S3 SESSION MANAGEMENT")
    print("="*80)
    
    # Get user ID for session management
    user_id = input("\nEnter your user ID (or press Enter for 'default'): ").strip()
    if not user_id:
        user_id = "default"
    
    print(f"\n✓ Session ID: user-{user_id}")
    print("✓ Sessions stored in S3")
    print("="*80 + "\n")
    
    chat_interface = ChatInterface(user_id=user_id)
    chat_interface.start_chat()
