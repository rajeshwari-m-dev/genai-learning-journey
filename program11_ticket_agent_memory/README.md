# Ticket Agent with Memory and Chat Page

The LangGraph ticket agent from Program 10, with **memory**, a **terminal chat loop** and a **Streamlit chat page**. The agent remembers what was said earlier in a conversation, so it can ask a question and wait for your answer.

## What it can do
- **Look up a ticket:** "What is the status of ticket T-101?"
- **Create a ticket:** "My VPN is not working, please raise a high priority ticket"
- **Ask for missing information.** If the priority is missing, the agent asks. You answer in the next message, and the agent remembers the issue.
- **Keep separate conversations.** Each `thread_id` has its own memory.
- **Say what it cannot do.** It cannot change or delete a ticket, and it tells the user so.

## What is new compared to Program 10
- A **checkpointer** (`MemorySaver`) saves the state of each conversation.
- A **`thread_id`** names each conversation.
- A **chat loop** with `input()`, so the program waits for your reply.
- A `thread N` command to switch between conversations while the program runs.
- A **Streamlit chat page** (`chat_ui.py`) on top of the same agent.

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

## Files
- `agent.py`: the LangGraph agent and the terminal chat loop
- `tools.py`: the two tools
- `chat_ui.py`: the Streamlit chat page

## Tools (in `tools.py`)
- `lookup_ticket(ticket_id)` returns the status of a ticket, or "Not found".
- `create_ticket(issue, category, priority)` checks the inputs, saves a new ticket, and returns the new ticket ID.

## Chat page (`chat_ui.py`)
- Shows the chat history on the page
- "Clear conversation" button in the sidebar. It starts a new thread.
- "Tool calls" box under an answer that shows which tool the agent used
- A friendly error message if the model call fails (the full error goes to the terminal)

The page uses `st.session_state` to keep the history and the `thread_id`, because Streamlit runs the whole file again on every message.

## How to use the terminal chat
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
- Streamlit

## How to run
1. Install the packages:
   ```
   pip install -r requirements.txt
   ```
2. Make a `.env` file with your key (do not upload this file):
   ```
   OPENAI_API_KEY=your_key_here
   ```
3. Run the terminal chat:
   ```
   python agent.py
   ```
4. Or run the chat page:
   ```
   streamlit run chat_ui.py
   ```

## What I tested
- Looking up an existing ticket
- Creating a ticket with the priority given, and with the priority missing (the agent asks)
- Memory: the same thread remembers, a new thread does not
- Asking to change a ticket after it is created. The agent says it cannot.
- A wrong API key on the chat page. The page shows a friendly error.

## What I learned
- A checkpointer plus a `thread_id` gives a LangGraph agent memory across messages.
- The `thread_id` keeps conversations apart, like one chat per user.
- `app.invoke` runs once and returns. To wait for the user's answer, I need a loop with `input()`.
- A system prompt guides the agent, but it is not a guarantee. In one test, the agent chose a priority without asking, because my words suggested it. For safety, I plan a human approval step in code.
- Testing an agent means reading the answers slowly. In one test, the agent offered to change a ticket, but it had no tool for it, and it created a duplicate ticket. I fixed it with a prompt rule, and I plan a duplicate check in the tool.
- Streamlit runs the whole file again on every message, so the history must be kept in `st.session_state`.

## Limitations
- `MemorySaver` keeps memory in RAM only. It is lost when the program stops.
- Tickets are kept in a Python list. They reset on each run.
- The agent cannot change or delete tickets.
- There is no duplicate ticket check in the tool yet.
- There is no human approval step yet.
- After an error on the chat page, the user's last message stays in the history without an answer.

## Next steps
- Add a knowledge-search tool with RAG (Program 12).
- Add an update tool and a duplicate ticket check.
- Add a human approval step with `interrupt` before actions that change data.
- Use a database for memory and tickets.