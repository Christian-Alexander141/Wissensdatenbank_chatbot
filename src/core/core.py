from fastapi import FastAPI
from agents.search_agent import agent

list_of_keywords = ["keyword1", "keyword2", "keyword3"]

app = FastAPI()

@app.get("/selektor")
def selektor(query: str):
    # Check if the query is empty 
    if not query:
        return {"error": "Query parameter is required."}
    
    # Check if the query contains an search keyword
    elif query in list_of_keywords:
        # Call the agent with the query
        response = agent.run(query)
        return {"response": response}



        
    else:
        return {"error": "Query not found"}

