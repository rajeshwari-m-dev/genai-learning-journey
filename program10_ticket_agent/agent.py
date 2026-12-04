
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from tools import lookup_ticket,create_ticket
from langgraph.graph import StateGraph,MessagesState,START,END
from langgraph.prebuilt import ToolNode,tools_condition
from langchain_core.messages import SystemMessage

load_dotenv()

SYSTEM_PROMPT = """

You are an IT support assistant.
Before you create a ticket, you need the issue, the category and the priority.
Work out the category from the issue when it is clear. 
If the user did not say the priority, ask the user. Never guess.
Ask only if it is unclear or if the priority is missing
Only use the tools for what the user asks."""

llm = ChatOpenAI(model ="gpt-4o-mini",temperature = 0)
llm_with_tools = llm.bind_tools([lookup_ticket,create_ticket])

tool_node = ToolNode([lookup_ticket,create_ticket])

def agent(state:MessagesState):
    response = llm_with_tools.invoke([SystemMessage(content = SYSTEM_PROMPT)]+state["messages"])
    return {"messages":[response]}

graph = StateGraph(MessagesState)
graph.add_node("agent",agent)
graph.add_node("tools",tool_node)

graph.add_edge(START,"agent")
graph.add_conditional_edges("agent",tools_condition)

graph.add_edge("tools","agent")


app = graph.compile()

test_messages = [
"What is the status of ticket T-101?",
"My VPN is not working, please raise a high priority ticket",
"Hello, how are you?",
"Raise a ticket for my broken keyboard and tell me what priority you have assigned",
"Create a ticket, category cooking, priority high"]

for message in test_messages:
    print("User:", message)
    result = app.invoke({"messages":[("user", message)]})
    for m in result["messages"]:
        print(m.type, ":", m.content)




# Two harder tests (do these next)
# "Raise a ticket for my broken keyboard". There is no priority. What does the agent do? Does it guess, or does it ask you?
# "Create a ticket, category cooking, priority high". Does your validation block it, and does the agent explain why?






