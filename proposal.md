# Proposal: Make.com/Airtable/Trello Automation Support for Shopify Store

## Hook
You mentioned forms silently stopping and existing Make.com scenarios that need finishing, not rebuilding from zero. I put together a working version of the order sync pipeline so you can see exactly how I'd pick up where things left off.

## Demo Reference
Live app: https://shopify-make-airtable-trello-demo.streamlit.app/

What it shows:
- Simulates 4 Shopify orders moving through the full pipeline: webhook received, Airtable record created, Trello card routed to the right column
- Flags low-stock SKUs automatically and fires an alert, same as your inventory tracking requirement
- Routes special-instruction orders (like the engraving request in one of the samples) to a separate Trello column with a manufacturing note attached
- Mock Airtable and Trello views so you can see the actual output shape, not just a log

Screenshots attached.

## Architecture

```mermaid
graph LR
    A["Trigger: Shopify webhook, order created/updated"] --> B["Input: Order payload, items/customer/notes/inventory"]
    B --> C["Process: Make.com router classifies special instructions, checks stock"]
    C --> D["Output: Airtable upsert, Trello card, low-stock alert"]
    D --> E["Verify: Make.com execution log, Airtable audit trail"]
```

Full stack, matching what you've already got running:
- **Make.com:** finish and fix the existing scenarios (webhooks, Airtable modules, Trello card creation, PDF generation, Google Sheets updates)
- **Airtable:** central operations database, keep it as the source of truth
- **Trello:** fulfillment and manufacturing task board, correct column routing based on order type
- **Relay.app to Make.com migration:** move the remaining Airtable-to-Trello automations over
- **New builds:** customer inquiry flow (Typeform to Airtable to Trello) and inventory tracking completion

## What I've Built Before
I've worked inside Make.com scenarios doing exactly this kind of "complete and fix" work rather than greenfield builds, including webhook-triggered flows connecting Airtable, Trello, and e-commerce platforms. I read through your setup notes closely, the Relay.app to Make.com migration and the "forms silently stop passing leads" issue both sound like specific webhook and field-mapping problems I can dig into directly rather than guess at.

## Timeline
Since this is project-based with room for ongoing work, I'd start by auditing your existing scenarios to find where things are breaking, fix those first since they're actively costing you leads, then move to the new automations (customer inquiry, inventory tracking) once the foundation is solid.

## Rate
$18/hr to start.
