from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

load_dotenv()

tickets = [
    {"id": "T-101", "issue":"VPN is not working" ,"category": "network", "priority": "high",   "status": "open"},
    {"id": "T-102", "issue":"I forgot my password", "category": "password",  "priority": "low",    "status": "closed"},
    {"id": "T-103", "issue":"My laptop screen is broken", "category": "hardware", "priority": "high",   "status": "open"},
    {"id": "T-104", "issue":"Zoom has no sound in meetings", "category": "software", "priority": "medium", "status": "open"},
    {"id": "T-105", "issue":"Please set up Python for me on my machine", "category": "software",  "priority": "high",   "status": "closed"},
]


@tool
def lookup_ticket(ticket_id:str)->str:
    """ Return the status of a ticket. ticket_id is the ticket number, like T-101.Use this tool when the user asks about the status of a ticket.
    """
    for ticket in tickets:
        if ticket_id == ticket["id"]:
            return ticket["status"]

    return "Not found"



@tool
def create_ticket(issue: str, category:str,priority: str) -> str:
    """
         Create a new support ticket.
    issue: short description of the problem.
    category: one of password, network, hardware, software, other.
    priority: one of low, medium, high.
    Use this tool when the user asks to raise or create a ticket.
    Do not guess priority. Ask the user if it is missing.
    """

    categories=["network", "password","software", "hardware", "other"] 
    priorities=["low","medium","high"]

    if category not in categories:
        return "Invalid Category.Use one of: network, password, software, hardware, other"
    


    if priority not in priorities:
        return "Invalid Priority"

    new_id = f"T-{101+len(tickets)}"

    tickets.append({"id":new_id,"issue":issue,"category":category,"priority":priority,"status":"open"})
    return f"Ticket {new_id} created"



llm = ChatOpenAI(model ="gpt-4o-mini",temperature = 0)
llm_with_tools = llm.bind_tools([lookup_ticket,create_ticket])
#response = llm_with_tools.invoke()
tools_by_name = {"lookup_ticket":lookup_ticket,"create_ticket":create_ticket}

    

test_messages = [
    "What is the status of ticket T-101?",
    "My VPN is not working, please raise a high priority ticket",
    "Hello, how are you?",
]

for message in test_messages:
    print("User:", message)
    response = llm_with_tools.invoke(message)
    
    for call in response.tool_calls:
        result = tools_by_name[call["name"]].invoke(call["args"])
        print("Tool:",call["name"],"->",result)

