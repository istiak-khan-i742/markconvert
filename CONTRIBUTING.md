# Contributing to MarkConvert

Thanks for your interest in improving MarkConvert! MarkConvert is a user-friendly web
interface built on top of Microsoft's [MarkItDown](https://github.com/microsoft/markitdown),
so non-technical users can convert documents to Markdown without touching a terminal.
It is not a fork of MarkItDown — MarkItDown remains the underlying conversion engine.

## Project structure

```
markconvert/
├── backend/
│   ├── main.py          # FastAPI app: /convert, /ai-generate
│   ├── ai_service.py    # Claude API calls for AI Study Tools
│   └── requirements.txt
├── frontend/
│   └── index.html       # Single-file UI
└── README.md
```

## Getting started

1. Fork and clone the repo
2. Set up the backend:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
   Copy the env template (optional, only needed for AI Study Tools):
   ```bash
   # macOS / Linux
   cp .env.example .env

   # Windows PowerShell
   Copy-Item .env.example .env
   ```
   Then start the server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
3. Open `frontend/index.html` in your browser
4. Make your changes, test locally, and open a pull request

## Ways to contribute

- **New format support** — MarkItDown supports more formats than this UI currently surfaces
  (e.g. EPUB, Outlook messages). Extend `ALLOWED_EXTENSIONS` in `backend/main.py`.
- **Bug fixes** — check open issues for anything tagged `bug`.
- **UI/UX improvements** — the frontend is a single `index.html`, easy to iterate on.
- **Docs** — clearer setup instructions, translated READMEs, etc. are always welcome.
- **AI Study Tools prompts** — improving the prompt templates in `backend/ai_service.py`
  for better summaries/flashcards/MCQs.

## Pull request guidelines

- Keep PRs focused — one feature or fix per PR
- Test your changes locally before submitting (both `/convert` and, if touched,
  `/ai-generate`)
- Describe what changed and why in the PR description

## Code of conduct

Please be respectful and constructive. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Questions

Open an issue if you're not sure where to start — happy to point you in the right direction.
