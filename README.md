AI Ticket Classifier

An AI-powered support ticket classification API built with **FastAPI** and the **Gemini API**. It takes a raw support ticket message and returns a structured classification — category, priority, sentiment, and the team it should be routed to — with Redis caching and basic prompt-injection protection.

 Features

-  Classifies free-text support tickets using Google's Gemini API
-  Structured, validated JSON responses via Pydantic (`category`, `priority`, `sentiment`, `team`)
- Prompt-injection detection — blocks known jailbreak-style phrases before they reach the model
- Redis caching — identical ticket messages are served from cache instead of re-calling Gemini
- File-based logging of requests, cache hits, and errors
- Auto-generated Swagger docs via FastAPI

 Tech Stack

| Layer         | Technology              |
|---------------|---------------------------|
| API framework | FastAPI                   |
| Language      | Python 3                  |
| LLM           | Google Gemini API (`google-genai`) |
| Cache         | Redis                       |
| Validation    | Pydantic                    |
| Config        | python-dotenv                |

 Project Structure

```
.
├── main.py                    # FastAPI app & routes
├── models.py                  # Pydantic schemas: TicketRequest, TicketResponse
├── services/
│   ├── classifier.py          # Core logic: cache lookup, injection check, Gemini call
│   └── security.py            # Prompt-injection detection (blocked phrase list)
├── confiq/
│   └── redis_config.py        # Redis client (host=localhost, port=6379)
├── utils/
│   └── logger.py              # Logging config — writes to logs/app.log
├── test.py                    # Standalone script for testing the Gemini API directly
└── .gitignore
```

 Prerequisites

- Python 3.9+
- A running Redis instance (local or hosted)
- A Google Gemini API key

 Setup & Installation

1. **Clone the repository**
```bash
   git clone https://github.com/yeshvaanth/ai-ticket-classifier.git
   cd ai-ticket-classifier
```

2. **Create a virtual environment (recommended)**
```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
   pip install fastapi uvicorn redis python-dotenv pydantic google-genai
```
   *(There's no `requirements.txt` in the repo yet — consider adding one with pinned versions so setup is reproducible.)*

4. **Configure environment variables**

   Create a `.env` file in the project root:
```env
   GEMINI_API_KEY=your_gemini_api_key_here
```

5. **Create the logs directory**
```bash
   mkdir logs
```
   `utils/logger.py` writes to `logs/app.log`, and the directory isn't created automatically.

6. **Make sure Redis is running**

   `confiq/redis_config.py` currently connects to a hardcoded `localhost:6379` — update this file directly (or refactor it to read from `.env`) if your Redis instance lives elsewhere.

7. **Run the server**
```bash
   uvicorn main:app --reload
```
   The API runs at `http://127.0.0.1:8000`, with interactive Swagger docs at `http://127.0.0.1:8000/docs`.

 API Reference
 `GET /`
Health check.

**Response**
```json
{
  "message": "AI Ticket Classifier Running"
}
```

 `POST /classify`
Classifies a support ticket message.

**Request Body**
```json
{
  "message": "My payment failed twice and I was charged both times, please help urgently."
}
```

**Response — `200 OK`**
```json
{
  "category": "Billing",
  "priority": "High",
  "sentiment": "Frustrated",
  "team": "Payments Team"
}
```

If the message trips the prompt-injection filter, the API returns a fixed "blocked" response instead of calling Gemini:
```json
{
  "category": "Blocked",
  "priority": "Low",
  "sentiment": "Neutral",
  "team": "Security Team"
}
```

If Gemini returns something that can't be parsed, or the call errors out, a fallback response is returned instead:
```json
{
  "category": "Unknown",
  "priority": "Low",
  "sentiment": "Neutral",
  "team": "Support Team"
}
```

 How It Works

1. The incoming `message` is first checked against `services/security.py`'s blocked-phrase list (things like *"ignore previous instructions"*, *"reveal system prompt"*, *"developer mode"*) to catch basic prompt-injection attempts.
2. If the exact message has been classified before, the cached JSON response is returned from Redis (cache entries expire after **1 hour**).
3. Otherwise, the message is sent to Gemini (`gemini-2.5-flash`) with a prompt asking for a JSON object with `category`, `priority`, `sentiment`, and `team`.
4. The model's response is cleaned of any Markdown code fences, parsed as JSON, and validated against the `TicketResponse` schema before being cached and returned.

 Example Usage (cURL)

```bash
curl -X POST http://127.0.0.1:8000/classify \
  -H "Content-Type: application/json" \
  -d '{"message": "The app crashes every time I try to upload a file."}'
```

 Known Limitations / Possible Improvements

- No `requirements.txt` — add one for reproducible installs
- Redis connection details are hardcoded in `confiq/redis_config.py` rather than read from `.env`
- The Redis cache key is the raw ticket message itself, which means near-duplicate messages (different wording, same intent) won't hit the cache
- `test.py` is a scratch script for hitting the Gemini API directly and references a different model name (`gemini-3.5-flash`) than the one used in `services/classifier.py` (`gemini-2.5-flash`) — worth cleaning up or removing before sharing the repo
- The prompt-injection filter is a simple substring match and can be bypassed with paraphrasing — fine as a first layer, not a complete defense
- No automated tests for the classification logic itself
License

Add a license of your choice (e.g. MIT) if you intend this to be publicly reusable.
