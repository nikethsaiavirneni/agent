import logging
import json
import sys
import io

# # Hide ALL logs first (before importing team)
# logging.getLogger().setLevel(logging.CRITICAL)
# logging.getLogger('botocore').setLevel(logging.CRITICAL)
# logging.getLogger('root').setLevel(logging.CRITICAL)
# logging.getLogger('strands').setLevel(logging.CRITICAL)

from teams.netsuite_team import netsuite_team

def get_netsuite_full_result(query: str) -> dict:
    """Get FULL netsuite_team result with ALL agents - formatted as JSON."""
    
    # Hide print() statements from agents
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    try:
        # Run query (all output hidden)
        result = netsuite_team(query)  # Runs all 5 agents
        
        # Restore output
        sys.stdout = old_stdout
        
        # Build JSON with ALL agents' responses
        full_result = {
            "query": query,
            "agents": {}
        }
        
        # Extract each agent's response
        for agent_name, node_result in result.results.items():
            agent_message = node_result.result.message
            content = agent_message.get("content", [])
            
            # Parse JSON text if it's the Reporter
            if agent_name == "NetSuiteReporter" and content:
                parsed_content = []
                for item in content:
                    if isinstance(item, dict) and "text" in item:
                        text = item["text"]
                        # Try to parse JSON from text
                        try:
                            json_start = text.find('{')
                            json_end = text.rfind('}')
                            if json_start != -1 and json_end != -1:
                                json_str = text[json_start:json_end+1]
                                parsed_json = json.loads(json_str)
                                parsed_content.append(parsed_json)
                            else:
                                parsed_content.append(item)
                        except:
                            parsed_content.append(item)
                    else:
                        parsed_content.append(item)
                content = parsed_content
            
            full_result["agents"][agent_name] = {
                "role": agent_message.get("role", ""),
                "content": content
            }
        
        return full_result
    
    except Exception as e:
        sys.stdout = old_stdout
        raise e

if __name__ == "__main__":
    # Test with your query
    query = "List top 5 customers by sales"
    
    # Get FULL result with ALL agents (no logs!)
    response = get_netsuite_full_result(query)
    
    # Print nicely
    print(json.dumps(response, indent=2))

