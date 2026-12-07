from skills.source_schema import run_check


if __name__ == "__main__":
    run_check(
        "Kiểm tra lược đồ đầu vào cho bước chẩn đoán chênh lệch.",
        (
            "record_date", "store_id", "product_id", "customer_id", "channel", "status",
            "discount_rate", "shelf_days_remaining",
        ),
        {
            "units.csv": ("store_id", "region"),
            "items.csv": ("product_id", "category"),
            "parties.csv": ("customer_id", "segment"),
        },
    )
