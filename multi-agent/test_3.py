import logging
import json
import sys
import io

# Hide ALL logs first (before importing team)
logging.getLogger().setLevel(logging.CRITICAL)
logging.getLogger('botocore').setLevel(logging.CRITICAL)

from teams.netsuite_team import netsuite_team

def get_executor_json(query: str) -> str:
    """Get NetSuite Executor's output - see what format it actually returns."""
    
    # Hide print() statements from agents
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    try:
        # Run query (all output hidden)
        result = netsuite_team(query)
        
        # Restore output
        sys.stdout = old_stdout
        
        # Get Executor result
        executor_result = result.results['NetSuiteExecutor'].result.message

        # Check if there's a tool call (handoff)
        if 'tool_calls' in executor_result and executor_result['tool_calls']:
            tool_call = executor_result['tool_calls'][0]
            handoff_message = json.loads(tool_call['function']['arguments'])
            return handoff_message.get('instructions', '')
        
        # Fallback: check if there's content (old format)
        if 'content' in executor_result and executor_result['content']:
            return executor_result['content'][0]['text']
        
        return "No data found"
    
    except Exception as e:
        sys.stdout = old_stdout
        raise e

if __name__ == "__main__":
    # Test with your query
    query = "List top 5 customers by sales"
    
    # Get Executor's handoff message (no logs!)
    response = get_executor_json(query)
    
    # Print the message
    print(response)

 