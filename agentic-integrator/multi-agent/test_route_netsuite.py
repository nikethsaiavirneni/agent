"""
Test file to directly call route_to_netsuite_team function
AND see the final agent response clearly
"""

from teams.netsuite_team import netsuite_team


def route_to_netsuite_team(query: str) -> str:
    """Route a query to the NetSuite team for processing."""
    import time
    
    print(f"\n{'='*80}")
    print(f"🚀 Starting NetSuite Team Execution")
    print(f"Query: {query}")
    print(f"{'='*80}\n")
    
    start_time = time.time()
    
    # Call the swarm - this returns a SwarmResult object
    result = netsuite_team(query)
    
    end_time = time.time()
    duration = end_time - start_time
    
    # The SwarmResult object contains:
    # - result.message = The final text response from the last agent (Reporter)
    # - result.results = Dictionary of all agent executions (NodeResult objects)
    # - str(result) = Converts to the final text response
    
    print(f"\n{'='*80}")
    print(f"✅ Execution Complete")
    print(f"Time taken: {duration:.2f} seconds")
    print(f"{'='*80}\n")
    
    # Extract the human-readable message from the Reporter
    # SwarmResult structure: result.results['NetSuiteReporter'].result.message
    try:
        reporter_node = result.results.get('NetSuiteReporter')
        if reporter_node and hasattr(reporter_node, 'result'):
            agent_result = reporter_node.result
            if hasattr(agent_result, 'message'):
                message = agent_result.message
                # Message is a dict with 'content' list
                if isinstance(message, dict):
                    content = message.get('content', [])
                    if content and isinstance(content, list) and len(content) > 0:
                        final_response = content[0].get('text', 'No text content found')
                    else:
                        final_response = str(message)
                else:
                    final_response = str(message)
            else:
                final_response = "Could not extract message from agent result"
        else:
            final_response = "Could not find NetSuiteReporter in results"
    except Exception as e:
        final_response = f"Error extracting response: {str(e)}\nFull result: {result}"
    
    print(f"{'='*80}")
    print(f"📝 FINAL AGENT RESPONSE (Human-Readable):")
    print(f"{'='*80}\n")
    print(final_response)
    print(f"\n{'='*80}\n")
    
    return final_response


if __name__ == "__main__":
    print("\nQuery: List top 5 customers by sales\n")
    route_to_netsuite_team("List top 5 customers by sales")