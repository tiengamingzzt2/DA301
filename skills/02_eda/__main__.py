from skills.source_schema import run_check


if __name__ == "__main__":
    run_check(
        "Kiểm tra lược đồ đầu vào cho EDA.",
        (
            "record_id", "status", "quantity", "unit_price", "unit_cost", "discount_rate",
            "shelf_days_remaining",
        ),
        {"events.csv": ("record_id", "event_score")},
    )
