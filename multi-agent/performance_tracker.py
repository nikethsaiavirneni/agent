"""
Performance Tracker for Multi-Agent System
Tracks timing and execution details for each agent
"""

import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from contextlib import contextmanager


class PerformanceTracker:
    """Tracks performance metrics for agent execution."""
    
    def __init__(self):
        self.steps: List[Dict[str, Any]] = []
        self.start_time = None
        self.end_time = None
        self.agent_stack: List[str] = []  # Track nested agent calls
        
    def start_tracking(self):
        """Start tracking a new query."""
        self.steps = []
        self.agent_stack = []
        self.start_time = time.time()
        
    @contextmanager
    def track_agent(self, agent_name: str, action: str = "Executing"):
        """Context manager to track an agent's execution."""
        # Record start
        start_time = time.time()
        indent_level = len(self.agent_stack)
        self.agent_stack.append(agent_name)
        
        step_start = {
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "agent": agent_name,
            "action": f"{action} (started)",
            "indent": indent_level,
            "time": start_time
        }
        self.steps.append(step_start)
        
        try:
            yield
        finally:
            # Record end
            end_time = time.time()
            duration = end_time - start_time
            self.agent_stack.pop()
            
            step_end = {
                "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
                "agent": agent_name,
                "action": f"{action} (completed)",
                "indent": indent_level,
                "time": end_time,
                "duration": duration
            }
            self.steps.append(step_end)
        
    def record_step(self, agent_name: str, action: str, details: str = ""):
        """Record a step in the execution."""
        step = {
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "agent": agent_name,
            "action": action,
            "details": details,
            "indent": len(self.agent_stack),
            "time": time.time()
        }
        self.steps.append(step)
        
    def end_tracking(self):
        """End tracking and calculate durations."""
        self.end_time = time.time()
        
    def get_summary(self) -> str:
        """Generate a formatted summary of the execution."""
        if not self.steps:
            return "No tracking data available"
            
        total_time = self.end_time - self.start_time if self.end_time else 0
        
        summary = f"""
╔══════════════════════════════════════════════════════════════════════╗
║                    PERFORMANCE TRACKING SUMMARY                       ║
╚══════════════════════════════════════════════════════════════════════╝

📊 DETAILED EXECUTION TIMELINE:

"""
        
        # Add each step with indentation
        for i, step in enumerate(self.steps, 1):
            indent = "  " * step.get("indent", 0)
            duration_str = ""
            if "duration" in step:
                duration_str = f"⏱️  {step['duration']:.2f}s"
            
            agent_emoji = self._get_agent_emoji(step['agent'])
            
            summary += f"{indent}├─ {agent_emoji} {step['agent']}\n"
            summary += f"{indent}│  ⏰ {step['timestamp']} | {step['action']}"
            if duration_str:
                summary += f" | {duration_str}"
            summary += "\n"
            
            if step.get('details'):
                summary += f"{indent}│  📝 {step['details'][:80]}\n"
            summary += f"{indent}│\n"
        
        # Add summary statistics
        summary += f"""
╔══════════════════════════════════════════════════════════════════════╗
║                         SUMMARY STATISTICS                            ║
╚══════════════════════════════════════════════════════════════════════╝

⏱️  Total Execution Time: {total_time:.2f}s ({total_time/60:.1f} minutes)
🔢 Total Steps: {len(self.steps)}

"""
        
        # Agent breakdown - only count completed executions
        agent_times = {}
        for step in self.steps:
            if "duration" in step and "(completed)" in step.get("action", ""):
                agent = step['agent']
                duration = step['duration']
                if agent not in agent_times:
                    agent_times[agent] = {'count': 0, 'total_time': 0, 'executions': []}
                agent_times[agent]['count'] += 1
                agent_times[agent]['total_time'] += duration
                agent_times[agent]['executions'].append(duration)
        
        if agent_times:
            summary += "👥 AGENT PERFORMANCE BREAKDOWN:\n\n"
            for agent, stats in sorted(agent_times.items(), key=lambda x: x[1]['total_time'], reverse=True):
                avg_time = stats['total_time'] / stats['count']
                percentage = (stats['total_time'] / total_time * 100) if total_time > 0 else 0
                emoji = self._get_agent_emoji(agent)
                
                summary += f"   {emoji} {agent}:\n"
                summary += f"      • Executions: {stats['count']}\n"
                summary += f"      • Total Time: {stats['total_time']:.2f}s ({percentage:.1f}%)\n"
                summary += f"      • Avg Time: {avg_time:.2f}s\n"
                summary += f"      • Min/Max: {min(stats['executions']):.2f}s / {max(stats['executions']):.2f}s\n\n"
        
        summary += "╚══════════════════════════════════════════════════════════════════════╝\n"
        
        return summary
    
    def _get_agent_emoji(self, agent_name: str) -> str:
        """Get emoji for agent type."""
        emoji_map = {
            "System": "🖥️",
            "CoordinatorTeam": "🎯",
            "CoordinatorPlanner": "📋",
            "CoordinatorRouter": "🔀",
            "CoordinatorReporter": "📊",
            "NetSuiteTeam": "💼",
            "NetSuitePlanner": "📝",
            "NetSuiteAdvisor": "🎓",
            "NetSuiteExecutor": "⚙️",
            "NetSuiteReporter": "📈",
            "MathTeam": "🔢",
            "MathPlanner": "🧮",
            "MathCalculator": "➗",
            "MathExplainer": "💡",
        }
        return emoji_map.get(agent_name, "🤖")
    
    def get_agent_stats(self, agent_name: str) -> Dict[str, Any]:
        """Get statistics for a specific agent."""
        agent_steps = [s for s in self.steps if s['agent'] == agent_name and 'duration' in s]
        if not agent_steps:
            return {}
            
        total_time = sum(s['duration'] for s in agent_steps)
        return {
            'executions': len(agent_steps),
            'total_time': total_time,
            'avg_time': total_time / len(agent_steps),
            'steps': agent_steps
        }


# Global tracker instance
tracker = PerformanceTracker()


def track_swarm_execution(swarm, query: str, team_name: str):
    """
    Execute a swarm with performance tracking.
    
    This wraps the swarm execution to track timing at the team level.
    
    Args:
        swarm: The Swarm instance to execute
        query: The query to process
        team_name: Name of the team for tracking
        
    Returns:
        The swarm execution result
    """
    with tracker.track_agent(team_name, "Team execution"):
        result = swarm(query)
    return result


__all__ = ['PerformanceTracker', 'tracker', 'track_swarm_execution']
