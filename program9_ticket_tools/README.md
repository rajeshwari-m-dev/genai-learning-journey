# Ticket Tools: Tool Calling with LangChain

A small Python program that shows how an LLM can choose and ask for a tool.

The LLM reads the user's message. It decides which tool is needed and which inputs to send. My code then runs the tool.

## Tools
- **`lookup_ticket(ticket_id)`** returns the status of a ticket, or "Not found".
- **`create_ticket(issue, category, priority)`** checks the inputs, then adds a new ticket and returns the new ticket ID.

The tickets are stored in a simple Python list. No real database is used.

## How it works
1. Each tool is a Python function with the `@tool` decorator and a docstring.
2. `llm.bind_tools([...])` gives the tool names, docstrings and inputs to the model.
3. The model answers with `response.tool_calls`. This is a request to run a tool. The model does not run it.
4. My code reads each tool call, finds the tool by name, and runs it with `.invoke(args)`.

## Safety check
`create_ticket` checks that `category` and `priority` are allowed values. If not, it returns an error message and no ticket is saved.
- category: network, password, software, hardware, other
- priority: low, medium, high

## Example output
```
User: What is the status of ticket T-101?
Tool: lookup_ticket -> open
User: My VPN is not working, please raise a high priority ticket
Tool: create_ticket -> Ticket T-106 created
User: Hello, how are you?
```
For "Hello", no tool is needed, so nothing runs.

## Tools used
- Python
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
3. Run the program:
   ```
   python program9_ticket_tools.py
   ```

## What I learned
- A tool is a normal Python function. The docstring tells the LLM when to use it.
- The LLM only asks for a tool. My code runs it.
- Tools must validate their inputs, because the LLM can make mistakes.

## Limitations
- The LLM does not yet write a final answer from the tool result. I will add this loop with LangGraph in the next program.
- Tickets are kept in memory, so they are lost when the program stops.
- There is no duplicate ticket check yet.