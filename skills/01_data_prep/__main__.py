from skills.source_schema import run_check


SALES_COLUMNS = (
    "record_id", "record_date", "store_id", "product_id", "customer_id", "channel",
    "quantity", "unit_price", "unit_cost", "discount_rate", "status", "shelf_days_remaining",
)

if __name__ == "__main__":
    run_check(
        "Kiểm tra lược đồ đầu vào cho bước chuẩn bị dữ liệu.",
        SALES_COLUMNS,
        {
            "units.csv": ("store_id", "unit_name", "region"),
            "items.csv": ("product_id", "item_name", "category", "standard_price", "sla_days"),
            "parties.csv": ("customer_id", "segment"),
            "events.csv": ("event_id", "record_id", "event_type", "event_date", "event_score"),
            "replay_batch.csv": SALES_COLUMNS,
        },
    )
