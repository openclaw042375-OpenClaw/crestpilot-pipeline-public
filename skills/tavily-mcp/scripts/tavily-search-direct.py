#!/usr/bin/env python3
"""
Tavily MCP Search — Direct API fallback
Uses Tavily REST API directly (not MCP) for reliability
"""

import sys
import json
import os
import urllib.request as req

def get_api_key():
    # Try env first
    key = os.getenv('TAVILY_API_KEY')
    if key:
        return key
    
    # Try creds file
    try:
        with open(os.path.expanduser('~/.openclaw/creds/tavily/api_key.txt')) as f:
            return f.read().strip()
    except:
        pass
    
    # Try openclaw.json
    try:
        with open('/Users/openclaw/.openclaw/openclaw.json') as f:
            obj = json.load(f)
            return obj.get('env', {}).get('TAVILY_API_KEY')
    except:
        pass
    
    return None

def tavily_search(query, max_results=5, search_depth='basic', include_images=False, include_answer=True):
    api_key = get_api_key()
    if not api_key:
        return {"ok": False, "error": "TAVILY_API_KEY not found"}
    
    payload = {
        "api_key": api_key,
        "query": query,
        "max_results": max_results,
        "search_depth": search_depth,
        "include_images": include_images,
        "include_answer": include_answer
    }
    
    try:
        request = req.Request(
            'https://api.tavily.com/search',
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        
        with req.urlopen(request, timeout=30) as response:
            data = json.load(response)
            return {
                "ok": True,
                "query": query,
                "answer": data.get('answer'),
                "results": data.get('results', []),
                "response_time": data.get('response_time')
            }
    
    except Exception as e:
        return {"ok": False, "error": str(e)}

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "error": "query required"}))
        sys.exit(1)
    
    query = sys.argv[1]
    max_results = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    search_depth = sys.argv[3] if len(sys.argv) > 3 else 'basic'
    include_images = sys.argv[4].lower() == 'true' if len(sys.argv) > 4 else False
    include_answer = sys.argv[5].lower() == 'true' if len(sys.argv) > 5 else True
    
    result = tavily_search(query, max_results, search_depth, include_images, include_answer)
    print(json.dumps(result, indent=2))
