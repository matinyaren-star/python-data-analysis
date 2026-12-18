import os
import duckdb
import altair as alt

# Get directory of current script for robust file reference
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
DATA_DIR = os.path.join(SCRIPT_DIR, 'data')

# Connect to an in-memory DuckDB database
print("Connecting to in-memory DuckDB database...")
con = duckdb.connect(database='sales')

def create_table(name: str):
    """
    Creates a table in the in-memory database by loading data from the corresponding Parquet file.
    """
    parquet_path = os.path.join(DATA_DIR, f"{name}.parquet").replace('\\', '/')
    con.execute(f"CREATE TABLE {name} AS SELECT * FROM '{parquet_path}'")

# Ensure the tables exist and load the parquet data into them
print("Copying dataset from Parquet files into DuckDB tables (customer, custorder, orderline)...")
create_table("customer")
create_table("custorder")
create_table("orderline")

# Check loaded table status
print("\nTables loaded successfully:")
for table in ['customer', 'custorder', 'orderline']:
    count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f" - Table '{table}': {count} rows")

# Query to find total sales by city
query = """
SELECT 
    c.city, 
    SUM(ol.linetotal) AS total_sales
FROM customer c
JOIN custorder co ON c.custno = co.custno
JOIN orderline ol ON co.orderno = ol.orderno
GROUP BY c.city
ORDER BY total_sales DESC
"""

print("\nRunning SQL query to retrieve total sales by city...")
df = con.execute(query).df()
print(df)

# Create a bar chart using Altair to visualize the result
print("\nGenerating Altair visualization...")
chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
    x=alt.X('city:N', sort='-y', title='City', axis=alt.Axis(labelAngle=0)),
    y=alt.Y('total_sales:Q', title='Total Sales (€)'),
    color=alt.Color('city:N', legend=None, scale=alt.Scale(scheme='tableau10')),
    tooltip=[
        alt.Tooltip('city:N', title='City'),
        alt.Tooltip('total_sales:Q', title='Total Sales (€)', format=',.2f')
    ]
).properties(
    title=alt.TitleParams(
        text='Total Sales by City',
        subtitle=['Data retrieved from Parquet files using in-memory DuckDB'],
        anchor='start',
        fontSize=16
    ),
    width=500,
    height=350
).configure_view(
    strokeWidth=0
)

# Save visualization
html_filename = os.path.join(SCRIPT_DIR, 'sales_by_city.html')
chart.save(html_filename)
print(f"Visualization saved to: {html_filename}")

con.close()



