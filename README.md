# Curobo AI Assistant

An isolated, WhatsApp-style conversational agent for **Curobo**, a premium
at-home pet grooming service in Mumbai. Curobo offers dog grooming and cat
grooming at the customer's home, with certified groomers, vet-approved products
and cage-free, comfort-first sessions. The business address listed on the
website is Lodha New Cuff Parade, Wadala, Near Wadala TT, Mumbai, Maharashtra
400037.

This is a **prototype demonstration**. It is not connected to the brand's live
WhatsApp, booking, payment or appointment systems, and it cannot confirm prices,
appointment slots, groomer assignments, bookings or payments.

## What it does

- Holds a natural, conversation-first chat with real conversation history.
- Answers general pet-grooming questions separately from verified business
  facts.
- Keeps replies short (normally 2-5 sentences, one follow-up question).
- Uses an in-memory conversation store only: no customer data is written to disk.
- Runs in deterministic mock mode until **Curobo-specific** Groq values
  are configured.
- Shows provenance for every business fact in `data/knowledge/`.

## Business facts

All business-specific claims come from `data/knowledge/business.json`, with
source URLs and access dates in `data/knowledge/sources.json` and
`data/knowledge/evidence_ledger.json`. The official website
(https://curobo.in) was reviewed on 2026-12-13.

Key details:

- Address: Lodha New Cuff Parade, Wadala, Near Wadala TT, Mumbai, Maharashtra
  400037 (grooming is delivered at the customer's home)
- Phone: +91 98196-99605 and +91 77100-36826
- WhatsApp booking link: `wa.me/919819699605` (+91 98196-99605)
- Email: hello@curobo.in
- Hours: the footer lists Monday to Friday, 9:00 AM to 5:00 PM, while the
  homepage and Reviews page advertise 7-day weekly availability. The site
  conflicts, so both are stated with a confirm-with-Curobo caveat.
- Service area: at-home grooming in Mumbai; the website publishes no detailed
  list of covered localities
- Services: bath and spa, nail care, tick and flea care, haircut and styling,
  coat and de-shedding care, dental cleaning, ear and eye care, plus a pre-groom
  health and coat assessment
- Packages: Essential Care (routine maintenance and comfort grooming), Crafted
  Shape (periodic haircut and styling), Comfort Groom (the most comprehensive,
  with a calming massage, advanced coat conditioning and premium paw care)
- Prices: **no grooming prices are published** on the reviewed pages, so every
  rate is quoted on enquiry
- Payment and policy: the website publishes no payment, deposit, cancellation,
  rescheduling or refund terms
- Booking: website enquiry forms (including separate dog and cat grooming
  forms), phone, WhatsApp or email, with the team confirming the slot afterwards

The assistant must not invent any price, discount, offer, availability,
appointment confirmation, groomer detail, product brand or policy, and must tell
the customer that Curobo confirms final pricing and availability directly.

## Safety rules

- No invented prices, discounts, offers, availability, inclusions, policies,
  contact details, booking statuses, groomer credentials or callbacks.
- A customer's own budget, date and locality are treated as enquiry context,
  never as a business price or confirmation.
- If no currency is stated, the assistant asks which currency instead of
  assuming one.
- No medical, skin, parasite or vaccination advice; health questions are
  referred to a veterinarian.
- No false handoff: the assistant cannot forward an enquiry to a person.
- Provider errors are reported honestly; mock text is never substituted for a
  failed live AI response.
- Hours are quoted with a caveat and never presented as live status.

## Project layout

```
curobo-agent/
  main.py                       FastAPI app, health check, static hosting
  app/
    API/chat.py                 HTTP and WebSocket chat endpoints
    API/whatsapp.py             Disabled WhatsApp integration stub
    Core/config.py              Settings and environment handling
    Core/memory_store.py        Bounded in-memory conversation store
    Models/business.py          Provenance-labelled knowledge models
    Services/ai_provider.py     Mock and optional Groq providers, guardrails
    Services/conversation_engine.py  Intent, context and reply orchestration
    Services/knowledge.py       Knowledge loaders
  data/knowledge/               Business facts, sources and evidence ledger
  static/                       Chat interface
  Tests/                        Unit and integration tests
  render.yaml                   Render Blueprint (autoDeploy: false)
```

## Run locally

```powershell
cd curobo-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8024
```

`.env` keeps `AI_PROVIDER_MODE=auto`, so the Groq key is used whenever it is
present. To force deterministic offline replies for a demo, set
`$env:AI_PROVIDER_MODE = "mock"` in that terminal before starting the app.

Open http://127.0.0.1:8024. Localhost is only for development; deployment
targets Render directly.

### Check whether the AI is actually connected

- The chat header shows **AI connected** when Groq is active, or
  **Mock demo mode - AI not connected** when it is not.
- `GET /health` reports `ai_provider_mode`, `provider_status` and
  `groq_configured`.
- If you see mock mode in a deployment, the server is missing `GROQ_API_KEY` or
  `GROQ_MODEL`. Add them in the Render dashboard and redeploy. The app never
  pretends mock replies are AI output.

## Run the tests

```powershell
python -m pytest -q
```

Tests never call a real AI provider and never spend API credits.

## Provider configuration

The default `AI_PROVIDER_MODE=auto` uses Groq only when **both** `GROQ_API_KEY`
and `GROQ_MODEL` are set; otherwise it stays in deterministic mock mode.

The demo Groq key is stored in the local gitignored `.env` (and in the Render
dashboard), never in the repository. For a real client, use a separate API key.

## Render deployment

See `DEPLOY_RENDER.md`. The blueprint sets `autoDeploy: false`, so no release
happens without an explicit human action.

## Limitations

- No live WhatsApp connection.
- No booking, payment or provider API access.
- No persistent customer storage.
- Website content can change at any time and is not a live quote.
