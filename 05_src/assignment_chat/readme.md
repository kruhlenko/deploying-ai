# Capital Advisor

A chat assistant for business owners exploring loan readiness and the Canadian lending landscape. It answers questions about interest rates, lending concepts, and loan costs in a straightforward, advisor-like tone.

## Services

### Service 1: Bank of Canada API
Fetches the current overnight rate and chartered bank prime rate from the [Bank of Canada Valet API](https://www.bankofcanada.ca/valet/docs). The overnight rate (`V39078`) is a daily series, the prime rate (`V80691311`) is weekly, so they are fetched separately to avoid date alignment gaps.

Data is attributed to the Bank of Canada (bankofcanada.ca) per their [Terms of Use](https://www.bankofcanada.ca/terms/).

### Service 2: Semantic Search
Answers conceptual questions by searching a knowledge base of Wikipedia articles on business finance topics (DSCR, term loans, working capital, collateral, etc.).

Content in `chroma_db/` is derived from Wikipedia and distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

**Embedding process:** Articles were fetched as plain text via the Wikipedia REST API, split into ~500-word chunks with 50-word overlap, and embedded with OpenAI `text-embedding-3-small`. The ChromaDB collection is persisted in `chroma_db/` and committed to the repo. The embedding step does not need to be re-run.

To rebuild from scratch:
```bash
cd 05_src/assignment_chat
python scripts/build_embeddings.py
```

### Service 3: Loan Calculator (Function Calling)
Two pure Python tools with no external dependencies:
- `calculate_monthly_payment`: fixed monthly payment using standard amortization
- `calculate_total_interest`: total interest paid over the loan term

The LLM extracts the relevant numbers from the user's message and calls whichever tool fits.

## Interface and Memory

Built with Gradio. The bot maintains conversation history across turns using a sliding window of the last 20 turns. Tool call exchanges (assistant tool_call message + tool results) are stored as atomic units so the window never splits a tool exchange, which would cause OpenAI to reject the request. The agent runs up to 5 LLM iterations per reply, allowing multi-step tool use within a single response.

## Guardrails

Two checks run on every message before it reaches the LLM:
- **Prompt protection:** blocks attempts to reveal or override the system prompt
- **Topic blocking:** refuses questions on topics forbidden as per the assignment

## Setup

```bash
python app.py
```

## Project Structure

```
05_src/assignment_chat/
├── app.py                             # Gradio UI
├── agent.py                           # LLM orchestration, tool schemas, agentic loop
├── system_prompt.py                   # Personality and behavioral rules
├── guardrails.py                      # Pre-LLM checks
├── memory.py                          # Conversation history with sliding window
├── scripts/
│   └── build_embeddings.py            # Run once to build chroma_db/
├── services/
│   ├── api_service.py                 # Service 1: Bank of Canada Valet API
│   ├── semantic_search_service.py     # Service 2: ChromaDB semantic search
│   └── calculator_service.py          # Service 3: loan payment calculator
└── chroma_db/                         # Pre-built embeddings (committed to repo)
```