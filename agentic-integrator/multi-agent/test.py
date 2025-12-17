# Add this at the bottom of netsuite_team.py (after __all__)
from teams.netsuite_team import netsuite_team

def get_final_response(query: str) -> dict:
    """
    Call NetSuite team and return ONLY the final JSON response.
    
    Args:
        query: User's question
    
    Returns:
        Clean dict with: status, query, summary, results, answer
    """
    import json
    
    # Run the team
    result = netsuite_team(query)
    
    # Get Reporter's final message
    try:
        reporter = result.results.get('NetSuiteReporter')
        message = reporter.result.message
        text = message['content'][0]['text']
        
        # Parse JSON
        start = text.find('{')
        end = text.rfind('}')
        
        if start != -1 and end != -1:
            data = json.loads(text[start:end+1])
            return {
                "status": data.get("status", "success"),
                "query": data.get("original_query", query),
                "summary": data.get("summary", ""),
                "results": data.get("detailed_results", []),
                "answer": data.get("conclusion", "")
            }
    except:
        pass
    
    return {"status": "error", "message": "Failed to get response"}


if __name__ == "__main__":
    import json
    
    # Your query here
    query = "List top 5 customers by sales"
    
    print(f"\n{'='*80}")
    print(f"Query: {query}")
    print(f"{'='*80}\n")
    
    # Get response
    response = get_final_response(query)
    
    # Print JSON response
    print(json.dumps(response, indent=2))
    print()