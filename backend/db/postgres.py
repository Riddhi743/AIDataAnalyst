from sqlalchemy import create_engine, text
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))
def setup_sample_data():
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sales (
                id SERIAL PRIMARY KEY,
                product VARCHAR(100),
                category VARCHAR(50),
                revenue FLOAT,
                quantity INT,
                sale_date DATE
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS conversations (
                id SERIAL PRIMARY KEY,
                session_id VARCHAR(100),
                user_query TEXT,
                agent_used VARCHAR(50),
                response TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """))

        # Only seed if the table is actually empty — this is what makes it safe to re-run
        existing = conn.execute(text("SELECT COUNT(*) FROM sales")).scalar()
        if existing == 0:
            conn.execute(text("""
                INSERT INTO sales (product, category, revenue, quantity, sale_date)
                VALUES
                    ('Laptop Pro',    'Electronics', 85000, 10, '2024-01-15'),
                    ('Phone X',       'Electronics', 45000, 30, '2024-01-20'),
                    ('Desk Chair',    'Furniture',   15000, 25, '2024-02-01'),
                    ('Monitor 4K',    'Electronics', 30000, 15, '2024-02-10'),
                    ('Standing Desk', 'Furniture',   25000,  8, '2024-03-05')
            """))
            conn.commit()
            print("Sample data seeded.")
        else:
            print(f"Sales table already has {existing} rows — skipping seed.")
            
def run_query(sql: str) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)

if __name__ == "__main__":
    setup_sample_data()
    result = run_query(
        "SELECT category, SUM(revenue) as total_revenue "
        "FROM sales GROUP BY category ORDER BY total_revenue DESC"
    )
    print(result)