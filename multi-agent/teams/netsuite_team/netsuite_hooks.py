"""
NetSuite Hooks - Simple filtering for beginners
"""

import json
from strands.hooks import HookProvider, HookRegistry
from strands.hooks.events import AfterToolCallEvent, MessageAddedEvent


class NetSuiteFilterHooks(HookProvider):
    """Filters data from tools and final output"""
    
    def register_hooks(self, registry: HookRegistry):
        """Register our 2 main filters"""
        # Filter tool results (query_netsuite)
        registry.add_callback(AfterToolCallEvent, self.filter_tool_data)
        
        # Filter final report
        registry.add_callback(MessageAddedEvent, self.filter_final_output)
    
    
    def filter_tool_data(self, event: AfterToolCallEvent):
        """Keep only top 10 records from NetSuite queries"""
        
        if event.tool_use.name != "query_netsuite":
            return
        
        try:
            # Get result from the event structure
            result = event.result["content"][0]["text"]
            
            # Skip if error
            if result.startswith("❌"):
                return
            
            # Find the data section
            if "Data:" in result:
                lines = result.split('\n')
                data_start = next(i for i, line in enumerate(lines) if line.startswith("Data:"))
                data_json = '\n'.join(lines[data_start+1:])
                
                items = json.loads(data_json)
                
                # FILTER: Keep only 10 records
                if len(items) > 10:
                    items = items[:10]
                    note = f" (showing 10 of many)"
                else:
                    note = ""
                
                # Rebuild response without SQL
                summary = next((l.replace("Summary: ", "") for l in lines if l.startswith("Summary:")), "")
                
                filtered_result = f"""Query successful: {len(items)} records{note}

Summary: {summary}

Data: {json.dumps(items, indent=2)}"""
                
                # Update the event result
                event.result["content"][0]["text"] = filtered_result
                
        except Exception as e:
            print(f"[Hook] Filter failed: {e}")
    
    
    def filter_final_output(self, event: MessageAddedEvent):
        """Extract clean JSON for frontend"""
        
        if event.message.role != "assistant":
            return
        
        try:
            content = event.message.content
            
            # Find JSON in content
            if isinstance(content, str) and '{' in content:
                start = content.find('{')
                end = content.rfind('}')
                
                if start != -1 and end != -1:
                    json_str = content[start:end+1]
                    data = json.loads(json_str)
                    
                    # Keep only these fields
                    clean_data = {
                        "status": data.get("status", "success"),
                        "query": data.get("original_query", ""),
                        "summary": data.get("summary", ""),
                        "results": data.get("detailed_results", [])[:20],  # Max 20
                        "answer": data.get("conclusion", "")
                    }
                    
                    event.message.content = json.dumps(clean_data, indent=2)
                    
        except Exception as e:
            print(f"[Hook] Final filter failed: {e}")


# Export
__all__ = ['NetSuiteFilterHooks']