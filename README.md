# Shopify → Airtable → Trello Sync Pipeline — Demo

Streamlit demo of the order-to-fulfillment automation described in the job: Shopify orders synced into Airtable, routed to Trello, with low-stock alerts.

## What It Does

- Simulates Shopify order webhooks landing in the pipeline
- Creates/updates the Airtable "Orders" record for each order
- Routes each order to the correct Trello column (Fulfillment Queue vs. Special Instructions)
- Flags low-stock SKUs and fires an alert
- Shows the full per-order pipeline trace, plus mock Airtable and Trello views

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## With Claude API

Add your Anthropic API key in the sidebar to classify special-instruction orders (e.g. engraving requests) live via Claude.
Without a key, the app uses rule-based keyword classification on the order notes.

## Production Architecture

In production this runs inside Make.com, on the client's existing stack:
- **Trigger:** Shopify webhook (order created/updated)
- **Processing:** Router/filter modules + Claude for special-instruction edge cases
- **Output:** Airtable upsert, Trello card, Slack/email low-stock alert
- **Verification:** Make.com execution history + Airtable audit log

## Demo Limitations

- This is an MVP demo — 4 sample orders, mock Airtable/Trello views (not live API calls)
- Production version would add: live Shopify/Airtable/Trello API integration, Google Sheets manufacturing sync, Relay.app migration
