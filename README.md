# AI Website Link Analysis API

Python 3 + FastAPI + Google Gemini. Implements the five analysis sections from the
provided practical-test specification.

## Project structure

```text
ai-link-analysis/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── services/
│   │   ├── website_extractor.py
│   │   ├── llm_service.py
│   │   ├── analysis_service.py
│   │   └── competitor_service.py
│   └── utils/
│       └── validators.py
├── tests/
│   └── test_link_analysis.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 1. Requirements

- Python 3.10 or newer
- A Google Gemini API key from https://aistudio.google.com/apikey
- Internet access to fetch public websites and call Gemini

## 2. Install

Windows PowerShell:

```powershell
cd ai-link-analysis
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS/Linux:

```bash
cd ai-link-analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and replace the placeholder:

```env
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.8-flash
```

Do not add `Bearer`, do not call it an access token, and do not commit `.env` to GitHub.
The Gemini SDK uses the API key directly. No OAuth token is required.

## 3. Start server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open API docs: http://localhost:8000/docs

## 4. Test endpoint

POST `http://localhost:8000/link-analysis`

JSON body:

```json
{
  "url": "https://example.com"
}
```

Example cURL:

```bash
curl -X POST "http://localhost:8000/link-analysis" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

The response contains `success`, `website`, `brand`, and `analysis`, with:
1. competitor analysis
2. five target search queries
3. SEO improvements
4. up to five top services
5. target audience identification

## 5. Common Gemini API errors

- `GEMINI_API_KEY is missing`: `.env` is missing, misnamed, or not in the project root.
- `400 INVALID_ARGUMENT`: request/model parameters or prompt format may be invalid.
- `401 UNAUTHENTICATED`: key is invalid, not being sent correctly, or a key is mistakenly
  being used as an OAuth Bearer token. For the native Gemini API, use the SDK as implemented.
- `403 PERMISSION_DENIED`: API/project restrictions, billing, region, or quota access may block
  the request. Read the provider message.
- `404 NOT_FOUND`: model identifier may not be available to your project.
- `429 RESOURCE_EXHAUSTED`: quota/rate limit reached.
- `5xx`: provider-side temporary failure; retry later.

The API returns Google's error text in FastAPI's `detail.provider_error`. Never share your
actual API key when asking for debugging help.

## 6. Tests

```bash
pytest -q
```

## Notes and limitations

- The extractor reads the submitted page's HTML only. Sites rendered entirely by JavaScript,
  protected by login, blocked by bot protection, or inaccessible from your network may fail.
- Competitor suggestions are explicitly labelled as AI-generated hypotheses. Verified competitor
  research requires external research/data sources, which this starter does not call.
- Search query suggestions are recommendations, not measured search volume or ranking data.
- Website URL validation blocks non-public DNS/IP targets and refuses redirects. For a production
  deployment, add DNS-rebinding-resistant outbound networking controls and a dedicated fetch proxy.
- Test against websites you are authorized to analyze.
