from datetime import date
from sqlalchemy import text

from app.database import engine


def search_invoices(
    vendor=None,
    invoice_number=None,
    status="all",
    due_from=None,
    due_to=None
):

    conditions = [
        "i.review_status = 'verified'"
    ]

    params = {}

    if vendor:
        conditions.append(
            "strpos(lower(v.name), lower(:vendor)) > 0"
        )
        params["vendor"] = vendor

    if invoice_number:
        conditions.append(
            "lower(i.invoice_number) = lower(:invoice_number)"
        )
        params["invoice_number"] = invoice_number

    if status == "pending":
        conditions.append("i.remaining_balance > 0".replace(
            "i.remaining_balance",
            "(i.total_amount - i.paid_amount)"
        ))

    elif status == "paid":
        conditions.append(
            "i.payment_status = 'paid'"
        )

    elif status == "overdue":
        conditions.append(
            "i.due_date < :today"
        )
        conditions.append(
            "(i.total_amount - i.paid_amount) > 0"
        )
        params["today"] = date.today()

    elif status != "all":
        raise ValueError("Invalid payment status")

    if due_from:
        conditions.append("i.due_date >= :due_from")
        params["due_from"] = date.fromisoformat(due_from)

    if due_to:
        conditions.append("i.due_date <= :due_to")
        params["due_to"] = date.fromisoformat(due_to)

    where_clause = " AND ".join(conditions)

    base_query = f"""
        FROM public.invoices i
        JOIN public.vendors v
            ON i.vendor_id = v.id
        WHERE {where_clause}
    """

    with engine.begin() as connection:

        connection.execute(
            text(
                "SET TRANSACTION ISOLATION LEVEL "
                "REPEATABLE READ, READ ONLY"
            )
        )

        count = connection.execute(
            text(f"SELECT COUNT(*) {base_query}"),
            params
        ).scalar_one()

        totals = connection.execute(
            text(f"""
                SELECT
                    i.currency,
                    SUM(i.total_amount) AS total_amount,
                    SUM(i.paid_amount) AS paid_amount,
                    SUM(
                        i.total_amount - i.paid_amount
                    ) AS remaining_balance
                {base_query}
                GROUP BY i.currency
            """),
            params
        ).mappings().all()

        records = connection.execute(
            text(f"""
                SELECT
                    v.name AS vendor_name,
                    i.invoice_number,
                    i.total_amount,
                    i.paid_amount,
                    i.total_amount - i.paid_amount
                        AS remaining_balance,
                    i.currency,
                    i.due_date,
                    i.payment_status
                {base_query}
                ORDER BY i.due_date ASC NULLS LAST
                LIMIT 50
            """),
            params
        ).mappings().all()

    return {
        "total_matching_invoices": count,
        "totals_by_currency": [
            dict(row) for row in totals
        ],
        "invoices": [
            dict(row) for row in records
        ],
        "results_truncated": count > 50
    }