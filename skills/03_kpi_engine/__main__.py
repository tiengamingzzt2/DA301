from skills.source_schema import run_check


if __name__ == "__main__":
    run_check(
        "Kiểm tra lược đồ đầu vào cho bước tính KPI.",
        (
            "record_date", "store_id", "status", "quantity", "unit_price", "unit_cost",
            "discount_rate", "shelf_days_remaining",
        ),
        {
            "targets.csv": ("month", "store_id", "revenue_target"),
            "context.csv": ("month", "store_id", "promo_index", "operating_days"),
        },
    )
