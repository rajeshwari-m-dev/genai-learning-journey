

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from tools import lookup_ticket,create_ticket
from langgraph.graph import StateGraph,MessagesState,START,END
from langgraph.prebuilt import ToolNode,tools_condition
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import MemorySaver
load_dotenv()

SYSTEM_PROMPT = """

You are an IT support assistant.
Before you create a ticket, you need the issue, the category and the priority.
Work out the category from the issue when it is clear. 
If the user did not say the priority, ask the user. Never guess.
Only use the tools for what the user asks.
You can only look up and create tickets. You cannot change or delete a ticket.
Never offer to change a ticket. After a ticket is created, do not offer to change it.
If the user asks to change a ticket, say you cannot do it."""

llm = ChatOpenAI(model ="gpt-4o-mini",temperature = 0)
llm_with_tools = llm.bind_tools([lookup_ticket,create_ticket])
memory = MemorySaver()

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


app = graph.compile(checkpointer=memory)


if __name__ == "__main__":
    config = {"configurable":{"thread_id":"1"}}
    while True:
        
        message = input("What can I do for you: ")

        if message.lower() == "exit":
            break
        if message.lower().startswith("thread "):
            thread = message.split()[1]
            config = {"configurable": {"thread_id": thread}}
            print("Switched to thread", thread)
            continue
        print("User:", message)
        result = app.invoke({"messages":[("user", message)]},config=config)
        print("Agent:",result["messages"][-1].content)


