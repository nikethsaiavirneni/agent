import logging
import json
import sys
import io

# Hide ALL logs first (before importing team)
logging.getLogger().setLevel(logging.CRITICAL)
logging.getLogger('botocore').setLevel(logging.CRITICAL)

from teams.netsuite_team import netsuite_team

def get_netsuite_json(query: str) -> dict:
    """Get NetSuite data as JSON - NO logs, NO agent conversations."""
    
    # Hide print() statements from agents
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    try:
        # Run query (all output hidden)
        result = netsuite_team(query)
        
        # Restore output
        sys.stdout = old_stdout
        
        # Extract JSON from Reporter
        text = result.results['NetSuiteReporter'].result.message['content'][0]['text']
        json_str = text[text.find('{'):text.rfind('}')+1]
        
        return json.loads(json_str)
    
    except Exception as e:
        sys.stdout = old_stdout
        raise e

if __name__ == "__main__":
    # Test with your query
    query = "List top 5 customers by sales"
    
    # Get clean JSON (no logs!)
    response = get_netsuite_json(query)
    print(response)
    
    # Print nicely
    print(json.dumps(response, indent=2))

 