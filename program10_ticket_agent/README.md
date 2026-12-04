# Ticket Agent: A Small LangGraph Agent

A small IT support agent built with LangGraph. The user writes a request in plain English. The agent decides if a tool is needed, runs it, and writes a final answer.

## What it can do
- **Look up a ticket:** "What is the status of ticket T-101?"
- **Create a ticket:** "My VPN is not working, please raise a high priority ticket"
- **Chat:** "Hello" gets a normal reply, with no tool.
- **Ask when information is missing.** If the priority is not given, the agent asks. It does not guess.

## Tools (in `tools.py`)
- `lookup_ticket(ticket_id)` returns the status of a ticket, or "Not found".
- `create_ticket(issue, category, priority)` checks the inputs, saves a new ticket, and returns the new ticket ID.

Tickets are kept in a simple Python list. No real database is used.

## How it works
```
START → agent → (tool request?) → yes → tools → back to agent
                                → no  → END
```
1. The user message goes into the state (`MessagesState`).
2. The `agent` node calls the LLM with the system prompt and all messages so far.
3. `tools_condition` checks the last message. If it has a tool request, the flow goes to the `tools` node. If not, the graph ends.
4. `ToolNode` runs the tool and adds the result to the messages.
5. The flow goes back to the `agent` node, and the LLM writes the final answer.

## Safety rules
- `create_ticket` accepts only allowed values.
  - category: password, network, hardware, software, other
  - priority: low, medium, high
- The system prompt tells the agent to ask for a missing priority, and never to guess.

## Example output
```
User: Raise a ticket for my broken keyboard
ai : The issue is a broken keyboard, which falls under the category of hardware.
     What priority would you like to assign to this ticket? (low, medium, high)

User: Create a ticket, category cooking, priority high
ai : The category "cooking" is not valid. The available categories are
     password, network, hardware, software, and other.
```

## Tools used
- Python
- LangGraph
- LangChain (`langchain-openai`, `langchain-core`)
- OpenAI `gpt-4o-mini`

## Project structure
```
program10_ticket_agent/
    tools.py            # the two tools and the ticket data
    agent.py            # the graph and the test run
    requirements.txt
    README.md
```

## How to run
1. Install the packages:
   ```
   pip install -r requirements.txt
   ```
2. Make a `.env` file with your key:
   ```
   OPENAI_API_KEY=your_key_here
   ```
3. Run the agent:
   ```
   python agent.py
   ```

## What I learned
- A LangGraph agent has a shared state, nodes and edges. A conditional edge decides the next step.
- The graph loops: after a tool runs, the result goes back to the LLM to write the final answer.
- A system prompt controls how the agent behaves. In my test, the agent first guessed a missing priority. A system prompt fixed it.
- Tools must validate their inputs.

## Limitations
- The agent has no memory between runs. Each question starts fresh.
- There is no duplicate ticket check yet.
- Tickets are lost when the program stops.
- There is no human approval step yet.

## Next steps
- Add memory with a checkpointer and `thread_id`.
- Add a chat loop and a Streamlit UI.
- Add a human approval step before actions that change data.