# Ticket Agent with Knowledge Search (RAG)

The IT support ticket agent from Program 11, with a third tool: **knowledge search** with RAG. The agent can look up tickets, create tickets, and answer how-to questions from a small IT knowledge base. It answers only from the documents, and it names the source file.

## What it can do
- **Answer how-to and policy questions** from the knowledge base: "How do I reset my VPN password?"
- **Look up a ticket:** "What is the status of T-101?"
- **Create a ticket:** it asks for the priority if it is missing, and works out the category itself.
- **Say "I have no information"** when the documents do not answer the question.
- **Keep separate conversations** with `thread_id`, and a chat page in Streamlit.

## What is new compared to Program 11
- `knowledge_base.py`: builds a FAISS index from the text files in `knowledge/`, and has a `search(question)` function.
- A new tool, `search_knowledge`, in `tools.py`.
- A longer system prompt, grouped into rules for problems, tickets and categories.

## How RAG works here
**Once, when the program starts:**
```
knowledge/*.txt -> DirectoryLoader -> RecursiveCharacterTextSplitter (300 / 50)
                -> OpenAI embeddings -> FAISS index
```
**For every question:**
```
User question -> agent (model) -> tool call: search_knowledge
              -> question embedded -> FAISS returns the 3 closest chunks (text + file name)
              -> tool message back to the agent -> model writes the answer from the text
```
The model gets text, not vectors.

## Files
- `agent.py`: the LangGraph agent and the terminal chat
- `tools.py`: `lookup_ticket`, `create_ticket`, `search_knowledge`
- `knowledge_base.py`: loading, chunking, embeddings, FAISS, `search()`
- `chat_ui.py`: the Streamlit chat page
- `knowledge/`: four sample text files for a fictional company (NovaTech). All content is made up.

## How to run
1. Install: `pip install -r requirements.txt`
2. Make a `.env` file (see `.env.example`) with your `OPENAI_API_KEY`. Do not upload it.
3. Terminal chat: `python agent.py` (type `thread 2` to switch conversation, `exit` to quit)
4. Chat page: `streamlit run chat_ui.py`
5. Test only the search: `python knowledge_base.py`

## Sample questions
- How do I reset my VPN password? (answers from `vpn_reset.txt`)
- How many characters must a password have? (answers from `password_policy.txt`)
- What is the status of T-101? (uses `lookup_ticket`)
- My printer is jammed. (no information in the knowledge base, so it offers to raise a ticket)
- My VPN is not working, please raise a high priority ticket. (creates a ticket, category network)
- Change T-101 to closed. (it says it cannot change tickets)

## What I tested
- Knowledge questions return the right steps with the source file name
- A question that is not in the documents gets "no information", not an invented answer
- Ticket lookup and creation, including a missing priority
- Memory across messages, and separate threads
- Follow-up messages such as "why?" (this found two prompt problems that I fixed)
- A wrong API key shows a friendly error on the chat page

## What I learned
- FAISS always returns the `k` closest chunks, even when none is related. "Not found" has to come from the prompt rule, or from a score threshold.
- `k` and `chunk_size` are different settings. `k` is how many chunks the search returns. `chunk_size` is how big each chunk is. If `k` is not given, the default is 4.
- A rule in the prompt can be read in a way I did not mean. Testing with follow-up messages found two cases.
- The model decides which tool to call. The tool does the work.

## Limitations
- Tickets are in a Python list, so they reset every run. Memory is in RAM only.
- The agent cannot change or delete tickets. There is no duplicate-ticket check yet.
- The search has no score threshold, so unrelated chunks can be returned. The prompt rule handles it.
- The index is built each time the program starts, which makes a few embedding calls.
- Only `.txt` files are loaded.
- The text of the question and the chunks is sent to the model provider. A real company would need access control and a private deployment.

## Next steps
- Capstone: employee ID in the state, tickets saved in a file or database, duplicate-ticket check, logging, and human approval before creating a ticket.
- Add a score threshold and PDF support.