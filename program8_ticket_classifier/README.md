# IT Ticket Classifier

A small Python program that sorts IT support tickets into a category and a priority.

It uses two steps:
1. **Keywords first.** This is fast and free.
2. **LLM only if needed.** If the keywords find nothing, a language model reads the ticket and answers.

## What it returns
- **category:** network, password, software, hardware, or other
- **priority:** low, medium, or high
- **reason:** one short sentence

The LLM answer always has the same shape. This is done with LangChain structured output and a Pydantic model.

## Example
```
[Keyword] VPN not connecting --> network
[LLM] Outlook will not open since the last update ---> software | high | The user cannot access Outlook, which is critical for their work.
```

## Tools used
- Python
- LangChain (`langchain-openai`)
- Pydantic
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
   python ticket_classifier.py
   ```

## What I learned
- Keywords are fast and cheap, but they do not understand meaning.
- An LLM understands meaning, but it costs money. So I use it only when needed.
- Clear field descriptions change the LLM answer. When the answer was wrong, I fixed the description.