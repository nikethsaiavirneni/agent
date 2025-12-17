"""
Coordinator Team Package
Exports the main Coordinator Swarm team creation function and session management
"""

from .team import create_coordinator_team, set_current_session, add_to_conversation_history

__all__ = ['create_coordinator_team', 'set_current_session', 'add_to_conversation_history']
