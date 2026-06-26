import pandas as pd
from xgboost import XGBRegressor
from backend.db.postgres import run_query

def get_monthly_revenue() -> pd.DataFrame:
    df = run_query("SELECT sale_date, revenue FROM sales ORDER BY sale_date")
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    monthly = df.groupby(df["sale_date"].dt.to_period("M"))["revenue"].sum().reset_index()
    monthly["month_index"] = range(len(monthly))
    return monthly

def predict_next_month_revenue() -> dict:
    monthly = get_monthly_revenue()

    if len(monthly) < 2:
        return {"error": "Not enough historical data to forecast. Need at least 2 months."}

    X = monthly[["month_index"]]
    y = monthly["revenue"]

    model = XGBRegressor(n_estimators=50, max_depth=2, learning_rate=0.3)
    model.fit(X, y)

    next_index = [[len(monthly)]]
    prediction = model.predict(next_index)[0]

    return {
        "predicted_revenue": float(prediction),
        "based_on_months": len(monthly),
        "historical_data": monthly[["sale_date", "revenue"]].astype(str).to_dict(orient="records")
    }

def run_ml_agent(question: str) -> dict:
    result = predict_next_month_revenue()
    return {"question": question, "result": result}

if __name__ == "__main__":
    print(run_ml_agent("Predict next month's revenue"))