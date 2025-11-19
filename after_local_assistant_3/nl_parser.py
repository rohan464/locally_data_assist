# nl_parser.py
import re
import pandas as pd

# Try importing helper if available (optional)
try:
    from analysis import top_n_by
except ImportError:
    top_n_by = None


def parse_and_answer(question, df):
    """
    Parse natural-language questions and return structured responses.

    Supports:
    - "total / sum" of numeric columns
    - "average / mean"
    - "top N by <column>"
    - "monthly trend"
    """

    q = question.lower().strip()

    # --- 1️⃣ Total or Sum ---
    if re.search(r"\b(total|sum|overall)\b", q):
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        if not numeric_cols:
            return "No numeric columns found to calculate total."

        # Check if a specific column is mentioned
        for col in numeric_cols:
            if col.lower() in q:
                return {
                    "operation": "sum",
                    "column": col,
                    "value": round(df[col].sum(), 2),
                }

        # Otherwise, show totals for all numeric columns
        return {
            "operation": "sum_all",
            "values": df[numeric_cols].sum().round(2).to_dict(),
        }

    # --- 2️⃣ Average / Mean ---
    if re.search(r"\b(mean|average|avg)\b", q):
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        if not numeric_cols:
            return "No numeric columns found to calculate average."

        for col in numeric_cols:
            if col.lower() in q:
                return {
                    "operation": "mean",
                    "column": col,
                    "value": round(df[col].mean(), 2),
                }

        return {
            "operation": "mean_all",
            "values": df[numeric_cols].mean().round(2).to_dict(),
        }

    # --- 3️⃣ Top N by Column ---
    m = re.search(r"top\s+(\d+)\s+by\s+([\w_]+)", q)
    if m:
        n = int(m.group(1))
        col_query = m.group(2)

        # Try to find matching column (case-insensitive)
        columns = df.columns.tolist()
        matched_col = next((c for c in columns if col_query.lower() in c.lower()), None)

        if not matched_col:
            return f"Could not find column matching '{col_query}'. Available columns: {columns}"

        # Use custom top_n_by if available, else fallback
        if top_n_by:
            result = top_n_by(df, matched_col, n)
        else:
            result = df.nlargest(n, matched_col)

        return {
            "operation": "top_n",
            "column": matched_col,
            "n": n,
            "rows": result.to_dict(orient="records"),
        }

    # --- 4️⃣ Monthly Trend ---
    if "monthly" in q or "month" in q:
        date_cols = [c for c in df.columns if "month" in c.lower() or "date" in c.lower()]
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        if not date_cols or not numeric_cols:
            return "Need at least one month/date column and one numeric column to show monthly trend."

        return {
            "operation": "monthly_trend",
            "date_col": date_cols[0],
            "value_col": numeric_cols[0],
        }

    # --- 5️⃣ Fallback ---
    return (
        "I didn't understand your question.\n"
        "Try examples like:\n"
        "- total Antenatal_Achieved\n"
        "- average Antenatal_Per\n"
        "- top 5 by Antenatal_Achieved\n"
        "- monthly trend"
    )
