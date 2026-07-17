import json
import os
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Shopify → Airtable → Trello Sync", page_icon="🔄", layout="wide")

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "sample_data", "sample_orders.json")
LOW_STOCK_THRESHOLD = 10


def _mock_classify_order(order: dict) -> dict:
    notes = order["notes"].lower()
    special = "engraving" in notes or "requested" in notes or "custom" in notes
    return {
        "needs_manufacturing_note": special,
        "manufacturing_note": "Custom engraving requested — route to production team before packing." if special else "",
        "trello_column": "Special Instructions" if special else "Fulfillment Queue"
    }


def _classify_with_claude(order: dict, api_key: str) -> dict:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""You triage e-commerce orders for a fulfillment pipeline.

Order notes: "{order['notes']}"
Items: {json.dumps(order['items'])}

Return ONLY valid JSON (no markdown):
{{
  "needs_manufacturing_note": <true|false>,
  "manufacturing_note": "<instruction for production team, empty string if none needed>",
  "trello_column": "<Fulfillment Queue|Special Instructions>"
}}"""
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )
        return json.loads(response.content[0].text)
    except Exception:
        return _mock_classify_order(order)


def load_orders() -> list[dict]:
    with open(SAMPLE_PATH) as f:
        return json.load(f)


def process_pipeline(orders: list[dict], api_key: str) -> list[dict]:
    processed = []
    for order in orders:
        classification = _classify_with_claude(order, api_key) if api_key else _mock_classify_order(order)
        low_stock_items = [i for i in order["items"] if i["stock_remaining"] < LOW_STOCK_THRESHOLD]
        log = [
            f"Webhook received: order {order['order_id']} ({order['status']})",
            f"Airtable record created — Orders table, status=Paid",
            f"Trello card created in \"{classification['trello_column']}\" column",
        ]
        if low_stock_items:
            for item in low_stock_items:
                log.append(f"⚠ Low-stock alert fired — {item['name']} at {item['stock_remaining']} units")
        if classification["needs_manufacturing_note"]:
            log.append("Manufacturing note attached to Trello card")
        log.append("Pipeline complete — order synced end to end")

        merged = dict(order)
        merged.update(classification)
        merged["low_stock_items"] = low_stock_items
        merged["log"] = log
        processed.append(merged)
    return processed


def main():
    st.title("🔄 Shopify → Airtable → Trello Sync Pipeline")
    st.caption("Simulates the full order-to-fulfillment automation: webhook → Airtable → Trello → inventory alerts")

    with st.sidebar:
        st.header("Configuration")
        api_key = st.text_input("Anthropic API Key (optional)", type="password",
                                 help="Leave blank to use rule-based classification")
        st.divider()
        st.header("Existing Stack (as described)")
        st.markdown("- **Make.com** — webhook triggers, scenario orchestration\n"
                     "- **Airtable** — central operations database\n"
                     "- **Trello** — fulfillment + manufacturing task board\n"
                     "- **Shopify** — storefront + order source\n"
                     "- **Google Sheets** — manufacturing order tracking")

    orders = load_orders()

    with st.spinner("Classifying orders..." if api_key else "Running pipeline on demo orders..."):
        processed = process_pipeline(orders, api_key)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Orders Synced", len(processed))
    special = sum(1 for o in processed if o["needs_manufacturing_note"])
    col2.metric("Special Instructions Routed", special)
    low_stock_count = sum(len(o["low_stock_items"]) for o in processed)
    col3.metric("Low-Stock Alerts Fired", low_stock_count)
    total_rev = sum(o["total"] for o in processed)
    col4.metric("Revenue Synced", f"${total_rev:,.2f}")

    st.divider()

    tab1, tab2, tab3 = st.tabs(["📋 Order Pipeline Log", "🗂️ Airtable View (mock)", "📌 Trello Board (mock)"])

    with tab1:
        st.subheader("Per-Order Pipeline Trace")
        for o in processed:
            flag = "🔴" if o["low_stock_items"] else ("🟣" if o["needs_manufacturing_note"] else "🟢")
            with st.expander(f"{flag} {o['order_id']} — {o['customer']} — ${o['total']:.2f}"):
                for line in o["log"]:
                    st.markdown(f"- {line}")
                if o["manufacturing_note"]:
                    st.info(f"**Manufacturing note:** {o['manufacturing_note']}")

    with tab2:
        st.subheader("Airtable — Orders Table")
        rows = [{
            "Order": o["order_id"], "Customer": o["customer"], "Total": f"${o['total']:.2f}",
            "Status": o["status"].title(), "Trello Column": o["trello_column"],
            "Low Stock Flag": "Yes" if o["low_stock_items"] else "No"
        } for o in processed]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tab3:
        st.subheader("Trello Board")
        board_cols = st.columns(2)
        for col_name, col_widget in zip(["Fulfillment Queue", "Special Instructions"], board_cols):
            with col_widget:
                st.markdown(f"**{col_name}**")
                cards = [o for o in processed if o["trello_column"] == col_name]
                if not cards:
                    st.caption("No cards")
                for o in cards:
                    st.markdown(
                        f"<div style='border:1px solid #ddd;border-radius:6px;padding:10px;margin-bottom:8px'>"
                        f"<b>{o['order_id']}</b><br>{o['customer']}<br>"
                        f"<span style='color:#888;font-size:12px'>${o['total']:.2f}</span>"
                        f"</div>", unsafe_allow_html=True
                    )

    st.divider()
    st.subheader("Production Architecture")
    st.markdown("""
    In production this runs entirely inside Make.com, on the client's existing stack:

    | Layer | Technology |
    |-------|-----------|
    | Trigger | Shopify webhook (order created/updated) — Make.com scenario |
    | Input | Order payload — items, customer, notes, inventory levels |
    | Processing | Router + filter modules classify special instructions; Claude/lookup table for edge cases |
    | Output | Airtable record upsert, Trello card creation with correct column, Slack/email low-stock alert |
    | Verification | Make.com execution history + Airtable audit log confirm every order synced exactly once |

    This directly completes the "finish and fix existing Make.com scenarios" scope from the job post —
    webhook → Airtable → Trello → inventory alerts, the same chain the client already has partially built.
    """)

    st.caption("Demo runs on 4 sample orders. Production processes every Shopify order in real time.")


if __name__ == "__main__":
    main()
