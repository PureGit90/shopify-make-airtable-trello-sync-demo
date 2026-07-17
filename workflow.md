# Shopify → Airtable → Trello Sync — Workflow

```mermaid
graph LR
    A["Trigger: Shopify webhook\norder created/updated"] --> B["Input: Order payload\nitems, customer, notes,\ninventory levels"]
    B --> C["Process: Make.com router\nClassify special instructions\nCheck stock thresholds"]
    C --> D["Output: Airtable upsert\nTrello card + column routing\nLow-stock Slack alert"]
    D --> E["Verify: Make.com execution log\nAirtable audit trail"]
```

## Layers

| Layer | Tech |
|-------|------|
| Trigger | Shopify webhook via Make.com |
| Input | Order payload (items, customer, notes, inventory) |
| Processing | Make.com router/filter + Claude for edge-case classification |
| Output | Airtable, Trello, Slack/email alert |
| Verification | Make.com execution history, Airtable audit log |
