# Ticket Agent with Memory

The LangGraph ticket agent from Program 10, with **memory** and a **chat loop**. The agent now remembers what was said earlier in a conversation, so it can ask a question and wait for your answer.

## What it can do
- **Look up a ticket:** "What is the status of ticket T-101?"
- **Create a ticket:** "My VPN is not working, please raise a high priority ticket"
- **Ask for missing information.** If the priority is missing, the agent asks. You answer in the next message, and the agent remembers the issue.
- **Keep separate conversations.** Each `thread_id` has its own memory.

## What is new compared to Program 10
- A **checkpointer** (`MemorySaver`) saves the state of each conversation.
- A **`thread_id`** names each conversation.
- A **chat loop** with `input()`, so the program waits for your reply.
- A `thread N` command to switch between conversations while the program runs.

## How it works
```
START → agent → (tool request?) → yes → tools → back to agent
                                → no  → END
```
The graph is the same as Program 10. The difference is how it is compiled and called:
```python
memory = MemorySaver()
app = graph.compile(checkpointer=memory)
config = {"configurable": {"thread_id": "1"}}
result = app.invoke({"messages": [("user", message)]}, config=config)
```
With the same `thread_id`, LangGraph loads the earlier messages and adds the new one.

## Tools (in `tools.py`)
- `lookup_ticket(ticket_id)` returns the status of a ticket, or "Not found".
- `create_ticket(issue, category, priority)` checks the inputs, saves a new ticket, and returns the new ticket ID.

## How to use
Type your message at the prompt. Special commands:
- `thread 2` switches to conversation 2 (any name or number works).
- `exit` stops the program.

## Example
```
You: Raise a ticket for my broken keyboard
Agent: The issue is a broken keyboard (hardware). What priority would you like: low, medium, or high?
You: medium
Agent: I have raised a ticket for your broken keyboard with medium priority. The ticket number is T-106.
You: thread 2
You: what was my first request
Agent: (does not know. This is a new conversation.)
You: thread 1
You: what was my first request
Agent: Your first request was to raise a ticket for your broken keyboard.
```

## Tools used
- Python
- LangGraph (`StateGraph`, `ToolNode`, `MemorySaver`)
- LangChain (`langchain-openai`, `langchain-core`)
- OpenAI `gpt-4o-mini`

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
- A checkpointer plus a `thread_id` gives a LangGraph agent memory across messages.
- The `thread_id` keeps conversations apart, like one chat per user.
- `app.invoke` runs once and returns. To wait for the user's answer, I need a loop with `input()`.
- A system prompt guides the agent, but it is not a guarantee. In one test, the agent chose a priority without asking, because my words suggested it. For safety, I plan a human approval step in code.

## Limitations
- `MemorySaver` keeps memory in RAM only. It is lost when the program stops.
- Tickets are kept in a Python list. They reset on each run.
- There is no duplicate ticket check yet.
- There is no human approval step yet.

## Next steps
- A Streamlit chat page (Program 11b).
- A database for memory and tickets.
- A human approval step with `interrupt` before actions that change data.