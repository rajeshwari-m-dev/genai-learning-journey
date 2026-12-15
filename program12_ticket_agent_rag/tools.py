from langchain_core.tools import tool
from knowledge_base import search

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


@tool
def search_knowledge(question:str)->str:

    """ 
    Search the IT knowledge base for how-to help and policies,
    such as resetting a VPN password, Wi-Fi problems, password rules
    and slow laptops.
    Use this for how-to and policy questions.
    Do not use it to check a ticket or to create a ticket.
    Returns text from the knowledge base with the file name of each part.

    """
    try:
        return search(question , k = 3)
    except Exception as e:
        print(e)
        return "The knowledge search is not working right now."
