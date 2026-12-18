# CustomerSales dashboard

A Streamlit dashboard that helps a sales manager see where sales are falling, so they can decide where to put sales effort and improve sales. Sales fell 20.1% in 2019, and the number of orders dropped every year (162, 149, 128). The dashboard answers five questions about this, each on its own page with its own filters.

## How to run it

1. Install the libraries (once): `pip install streamlit duckdb altair pandas`
2. Open a terminal in the Python database folder.
3. Run `py -m streamlit run dashboard_v2.py`
4. The dashboard opens at http://localhost:8501. Keep the terminal open while using it.

## Folder contents

| File | What it is |
| --- | --- |
| dashboard_v2.py | The dashboard |
| data/ | The four CustomerSales parquet files |
| .streamlit/config.toml | The colour theme and font |
| sales validation.xlsx | Excel pivot tables used to validate the results |

## Data

| File | Rows | Used for |
| --- | --- | --- |
| customer.parquet | 10 | City per customer |
| custorder.parquet | 439 | Order date per order |
| orderline.parquet | 530 | Sales (linetotal) per order line |
| product.parquet | 11 | Product name and category |

Orders run from January 2017 to December 2019. Sales is the sum of `linetotal`. Orders are counted with `COUNT(DISTINCT orderno)`, because one order can have several lines.

## The five pages

| Page | Question | Filters in the sidebar |
| --- | --- | --- |
| 1. Year comparison | How do sales and orders change compared with another year? | Year, compare with |
| 2. Monthly trend | How do orders and sales move over the months, and does the same pattern come back every year? | Years, orders or sales |
| 3. Year-to-date | How are sales so far this year, up to a chosen month, compared with the same period last year? | Year, up to month |
| 4. Cities | Which cities bring in the most sales, and where is the drop the biggest? | Year |
| 5. Products and categories | Which products and categories sell best, and in which months? | Category, month range |

Every page shows the total sales and orders of 2019 at the top, then that page's own number cards and charts.

## How it works

- The four parquet files are read with DuckDB and turned into pandas DataFrames.
- Every chart's data comes from a DuckDB SQL query. The filter values are put into the query with f-strings, so the results change when a filter changes.
- Streamlit runs the script again each time a filter changes.
- The charts are made with Altair, using the same colours for each year and category on every page.

## Validation

All results were checked against Excel. The same raw data (530 order lines) was copied into Excel, and each question was answered with a pivot table. The dashboard and Excel give the same numbers, for example 2019 sales of €36,570.20 (−20.1%) and January–June 2019 sales of €13,310.45 (−30.5%).
