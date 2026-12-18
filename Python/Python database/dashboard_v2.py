import streamlit as st
import duckdb
import altair as alt

st.set_page_config(page_title="CustomerSales dashboard", layout="wide")

# ---------- Card style: every container with a key starting with "card" becomes a white tile ----------
st.markdown("""
<style>
[class*="st-key-card"] {
    background-color: #FFFFFF;
    border-radius: 10px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
    padding: 6px 10px;
}
[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 600; }
[data-testid="stMetricLabel"] { color: #605E5C; }
</style>
""", unsafe_allow_html=True)

# ---------- Data: read the four parquet files into DataFrames ----------
orders = duckdb.sql("SELECT * FROM 'data/custorder.parquet'").df()
lines = duckdb.sql("SELECT * FROM 'data/orderline.parquet'").df()
customers = duckdb.sql("SELECT * FROM 'data/customer.parquet'").df()
products = duckdb.sql("SELECT * FROM 'data/product.parquet'").df()

# ---------- Fixed colours and formats, the same in every chart ----------
YEAR_COLORS = alt.Scale(domain=[2017, 2018, 2019], range=["#9ecae1", "#4292c6", "#08519c"])
CATEGORY_COLORS = alt.Scale(domain=["Luxury", "Organic", "Dairy"], range=["#6a51a3", "#41ab5d", "#fd8d3c"])
EURO = ",.2f"
MONTH_NAMES = "['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][datum.value - 1]"
MONTH_LIST = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def style(chart):
    """Gives every chart the same clean look: no frame, light grid, left-aligned title."""
    return chart.configure(font="Inter, sans-serif", background="#FFFFFF").configure_view(strokeWidth=0).configure_axis(
        labelColor="#605E5C", titleColor="#605E5C", gridColor="#EDEBE9",
        domainColor="#C8C6C4", tickColor="#C8C6C4", labelFontSize=12, titleFontSize=12,
    ).configure_title(
        anchor="start", fontSize=15, fontWeight=600, color="#252423", offset=12,
    ).configure_legend(
        labelColor="#605E5C", titleColor="#605E5C", orient="top",
    )


def euro(amount):
    """Writes an amount as €1,234.56, with the minus sign in front: -€1,234.56."""
    sign = "-" if amount < 0 else ""
    return f"{sign}€{abs(amount):,.2f}"


def card_metric(column, key, label, value, delta=None, note=None):
    """Shows one number on its own white card; a note is small grey text under it."""
    with column.container(border=True, key=f"card_{key}"):
        st.metric(label, value, delta)
        if note:
            st.caption(note)


def card_chart(column, key, chart):
    """Shows one chart on its own white card."""
    with column.container(border=True, key=f"card_{key}"):
        st.altair_chart(style(chart), use_container_width=True, theme=None)


# ---------- Sidebar: menu to pick a question ----------
st.sidebar.title("CustomerSales")
page = st.sidebar.radio(
    "Questions",
    ["1. Year comparison", "2. Monthly trend", "3. Year-to-date", "4. Cities", "5. Products and categories"],
)
st.sidebar.divider()
st.sidebar.subheader("Filters")

# ---------- Key numbers row (every page): latest year compared with the year before ----------
totals = duckdb.sql("""
SELECT YEAR(orders.orderdate) AS year,
       COUNT(DISTINCT orders.orderno) AS orders,
       ROUND(SUM(lines.linetotal), 2) AS sales
FROM orders
JOIN lines ON orders.orderno = lines.orderno
GROUP BY year
ORDER BY year
""").df()

latest = totals.iloc[-1]
before = totals.iloc[-2]
latest_year = int(latest["year"])

st.title("CustomerSales dashboard")
st.caption("Sales and orders 2017–2019")

top1, top2 = st.columns(2)
card_metric(top1, "top_sales", f"Total sales {latest_year}", f"€{latest['sales']:,.2f}",
            f"{(latest['sales'] - before['sales']) / before['sales'] * 100:.1f}% vs {latest_year - 1}")
card_metric(top2, "top_orders", f"Orders {latest_year}", int(latest["orders"]),
            f"{(latest['orders'] - before['orders']) / before['orders'] * 100:.1f}% vs {latest_year - 1}")


# ---------- Question 1: year-over-year ----------
def question_1():

    year = st.sidebar.selectbox("Year", [2017, 2018, 2019], index=2, key="q1_year")
    compare_year = st.sidebar.selectbox("Compare with", [2017, 2018, 2019], index=1, key="q1_compare")

    if year == compare_year:
        st.warning("Pick two different years.")
        return

    yoy = duckdb.sql(f"""
    SELECT YEAR(orders.orderdate) AS year,
           COUNT(DISTINCT orders.orderno) AS orders,
           ROUND(SUM(lines.linetotal), 2) AS sales
    FROM orders
    JOIN lines ON orders.orderno = lines.orderno
    WHERE YEAR(orders.orderdate) IN ({year}, {compare_year})
    GROUP BY year
    ORDER BY year
    """).df()

    # sales per month of the chosen year, to find its best month
    best_month = duckdb.sql(f"""
    SELECT MONTH(orders.orderdate) AS month, ROUND(SUM(lines.linetotal), 2) AS sales
    FROM orders
    JOIN lines ON orders.orderno = lines.orderno
    WHERE YEAR(orders.orderdate) = {year}
    GROUP BY month
    ORDER BY sales DESC
    LIMIT 1
    """).df().iloc[0]

    this_year = yoy[yoy["year"] == year].iloc[0]
    other_year = yoy[yoy["year"] == compare_year].iloc[0]

    sales_change = (this_year["sales"] - other_year["sales"]) / other_year["sales"] * 100
    orders_change = (this_year["orders"] - other_year["orders"]) / other_year["orders"] * 100
    sales_diff = this_year["sales"] - other_year["sales"]

    c1, c2, c3, c4 = st.columns(4)
    card_metric(c1, "q1_sales", f"Sales {year}", f"€{this_year['sales']:,.2f}", f"{sales_change:.1f}% vs {compare_year}")
    card_metric(c2, "q1_orders", f"Orders {year}", int(this_year["orders"]), f"{orders_change:.1f}% vs {compare_year}")
    card_metric(c3, "q1_diff", f"Difference vs {compare_year}", euro(sales_diff))
    card_metric(c4, "q1_best", f"Best month {year}", MONTH_LIST[int(best_month['month']) - 1],
                note=euro(best_month["sales"]))

    bars = alt.Chart(yoy).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=90).encode(
        x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("sales:Q", title="Sales (€)"),
        color=alt.Color("year:O", scale=YEAR_COLORS, legend=None),
        tooltip=[alt.Tooltip("year:O", title="Year"),
                 alt.Tooltip("sales:Q", title="Sales (€)", format=EURO),
                 alt.Tooltip("orders:Q", title="Orders")]
    )
    labels = bars.mark_text(dy=-10, fontWeight=600, color="#252423").encode(
        text=alt.Text("sales:Q", format=",.0f"), color=alt.value("#252423")
    )
    card_chart(st, "q1_chart", (bars + labels).properties(title=f"Sales {compare_year} and {year} (€)", height=340))


# ---------- Question 2: per month, per year ----------
def question_2():

    years = st.sidebar.multiselect("Years", [2017, 2018, 2019], default=[2017, 2018, 2019], key="q2_years")
    measure = st.sidebar.radio("Show", ["orders", "sales"], horizontal=True, key="q2_measure")

    if not years:
        st.warning("Pick at least one year.")
        return

    year_list = ", ".join(str(y) for y in years)

    monthly = duckdb.sql(f"""
    SELECT YEAR(orders.orderdate) AS year,
           MONTH(orders.orderdate) AS month,
           COUNT(DISTINCT orders.orderno) AS orders,
           ROUND(SUM(lines.linetotal), 2) AS sales
    FROM orders
    JOIN lines ON orders.orderno = lines.orderno
    WHERE YEAR(orders.orderdate) IN ({year_list})
    GROUP BY year, month
    ORDER BY year, month
    """).df()

    # all selected years added together per month, to find the busiest and quietest month
    per_month = monthly.groupby("month")[measure].sum()
    busiest = MONTH_LIST[int(per_month.idxmax()) - 1]
    quietest = MONTH_LIST[int(per_month.idxmin()) - 1]

    c1, c2, c3, c4 = st.columns(4)
    card_metric(c1, "q2_orders", "Orders (selected years)", int(monthly["orders"].sum()))
    card_metric(c2, "q2_sales", "Sales (selected years)", f"€{monthly['sales'].sum():,.2f}")
    card_metric(c3, "q2_busiest", f"Busiest month ({measure})", busiest)
    card_metric(c4, "q2_quietest", f"Quietest month ({measure})", quietest)

    y_title = "Sales (€)" if measure == "sales" else "Orders"

    chart = alt.Chart(monthly).mark_line(
        point=alt.OverlayMarkDef(size=60, filled=True), strokeWidth=3, interpolate="monotone"
    ).encode(
        x=alt.X("month:O", title=None, axis=alt.Axis(labelAngle=0, labelExpr=MONTH_NAMES)),
        y=alt.Y(f"{measure}:Q", title=y_title),
        color=alt.Color("year:O", scale=YEAR_COLORS, title="Year"),
        tooltip=[alt.Tooltip("year:O", title="Year"),
                 alt.Tooltip("month:O", title="Month"),
                 alt.Tooltip("orders:Q", title="Orders"),
                 alt.Tooltip("sales:Q", title="Sales (€)", format=EURO)]
    ).properties(title=f"{y_title} per month", height=380)

    card_chart(st, "q2_chart", chart)


# ---------- Question 3: year-to-date ----------
def question_3():

    ytd_year = st.sidebar.selectbox("Year", [2018, 2019], index=1, key="q3_year")
    ytd_month = st.sidebar.slider("Up to and including month", 1, 12, 6, key="q3_month")

    ytd = duckdb.sql(f"""
    SELECT YEAR(orders.orderdate) AS year,
           COUNT(DISTINCT orders.orderno) AS orders,
           ROUND(SUM(lines.linetotal), 2) AS sales
    FROM orders
    JOIN lines ON orders.orderno = lines.orderno
    WHERE YEAR(orders.orderdate) IN ({ytd_year}, {ytd_year - 1})
      AND MONTH(orders.orderdate) <= {ytd_month}
    GROUP BY year
    ORDER BY year
    """).df()

    ytd_this = ytd[ytd["year"] == ytd_year].iloc[0]
    ytd_last = ytd[ytd["year"] == ytd_year - 1].iloc[0]

    ytd_sales_change = (ytd_this["sales"] - ytd_last["sales"]) / ytd_last["sales"] * 100
    ytd_orders_change = (ytd_this["orders"] - ytd_last["orders"]) / ytd_last["orders"] * 100
    ytd_gap = ytd_this["sales"] - ytd_last["sales"]
    period = f"Jan–{MONTH_LIST[ytd_month - 1]}"

    c1, c2, c3 = st.columns(3)
    card_metric(c1, "q3_sales", f"Sales {period} {ytd_year}", f"€{ytd_this['sales']:,.2f}",
                f"{ytd_sales_change:.1f}% vs {ytd_year - 1}")
    card_metric(c2, "q3_orders", f"Orders {period} {ytd_year}", int(ytd_this["orders"]),
                f"{ytd_orders_change:.1f}% vs {ytd_year - 1}")
    card_metric(c3, "q3_gap", f"Gap vs {period} {ytd_year - 1}", euro(ytd_gap))

    bars = alt.Chart(ytd).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=90).encode(
        x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("sales:Q", title="Sales (€)"),
        color=alt.Color("year:O", scale=YEAR_COLORS, legend=None),
        tooltip=[alt.Tooltip("year:O", title="Year"),
                 alt.Tooltip("sales:Q", title="Sales (€)", format=EURO),
                 alt.Tooltip("orders:Q", title="Orders")]
    )
    labels = bars.mark_text(dy=-10, fontWeight=600, color="#252423").encode(
        text=alt.Text("sales:Q", format=",.0f"), color=alt.value("#252423")
    )
    card_chart(st, "q3_chart", (bars + labels).properties(
        title=f"Sales {period}: {ytd_year - 1} vs {ytd_year} (€)", height=340))


# ---------- Question 4: cities ----------
def question_4():

    city_year = st.sidebar.selectbox("Year", [2018, 2019], index=1, key="q4_year")

    cities = duckdb.sql(f"""
    SELECT customers.city,
           ROUND(SUM(CASE WHEN YEAR(orders.orderdate) = {city_year} THEN lines.linetotal ELSE 0 END), 2) AS sales_this_year,
           ROUND(SUM(CASE WHEN YEAR(orders.orderdate) = {city_year - 1} THEN lines.linetotal ELSE 0 END), 2) AS sales_last_year,
           ROUND(sales_this_year - sales_last_year, 2) AS change
    FROM orders
    JOIN customers ON orders.custno = customers.custno
    JOIN lines ON orders.orderno = lines.orderno
    WHERE YEAR(orders.orderdate) IN ({city_year}, {city_year - 1})
    GROUP BY customers.city
    ORDER BY sales_this_year DESC
    """).df()

    top_city = cities.iloc[0]
    drop_city = cities.sort_values("change").iloc[0]
    growth_city = cities.sort_values("change", ascending=False).iloc[0]
    dropped = int((cities["change"] < 0).sum())

    c1, c2, c3, c4 = st.columns(4)
    card_metric(c1, "q4_top", f"Top city {city_year}", top_city["city"], note=euro(top_city["sales_this_year"]))
    card_metric(c2, "q4_drop", "Biggest drop", drop_city["city"], euro(drop_city["change"]))
    card_metric(c3, "q4_growth", "Biggest growth", growth_city["city"], euro(growth_city["change"]))
    card_metric(c4, "q4_count", "Cities with lower sales", f"{dropped} of {len(cities)}")

    city_tooltip = [alt.Tooltip("city:N", title="City"),
                    alt.Tooltip("sales_this_year:Q", title=f"Sales {city_year} (€)", format=EURO),
                    alt.Tooltip("sales_last_year:Q", title=f"Sales {city_year - 1} (€)", format=EURO),
                    alt.Tooltip("change:Q", title="Change (€)", format=EURO)]

    sales_bars = alt.Chart(cities).mark_bar(color="#4292c6", cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
        x=alt.X("city:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("sales_this_year:Q", title="Sales (€)"),
        tooltip=city_tooltip
    )
    sales_labels = sales_bars.mark_text(dy=-9, fontWeight=600, color="#252423").encode(
        text=alt.Text("sales_this_year:Q", format=",.0f")
    )

    change_bars = alt.Chart(cities).mark_bar(cornerRadius=4).encode(
        x=alt.X("city:N", sort=list(cities.sort_values("change")["city"]), title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("change:Q", title="Change (€)",
                scale=alt.Scale(domain=[min(cities["change"].min() * 1.25, 0), max(cities["change"].max() * 1.25, 0)])),
        color=alt.condition(alt.datum.change < 0, alt.value("#d13438"), alt.value("#107c10")),
        tooltip=city_tooltip
    )
    # labels above the green bars and below the red bars
    growth_labels = change_bars.transform_filter(alt.datum.change >= 0).mark_text(
        dy=-9, fontWeight=600, color="#252423").encode(text=alt.Text("change:Q", format="+,.0f"))
    drop_labels = change_bars.transform_filter(alt.datum.change < 0).mark_text(
        dy=9, fontWeight=600, color="#252423").encode(text=alt.Text("change:Q", format="+,.0f"))

    col1, col2 = st.columns(2)
    card_chart(col1, "q4_sales", (sales_bars + sales_labels).properties(
        title=f"Sales per city {city_year} (€)", height=360))
    card_chart(col2, "q4_change", (change_bars + growth_labels + drop_labels).properties(
        title=f"Change per city: {city_year} vs {city_year - 1} (€)", height=360))


# ---------- Question 5: products and categories ----------
def question_5():

    category_names = {"All": None, "Luxury": "lux", "Organic": "bio", "Dairy": "zuv"}
    category = st.sidebar.selectbox("Category", list(category_names.keys()), key="q5_category")
    months = st.sidebar.slider("Month range", 1, 12, (1, 12), key="q5_months")

    if category_names[category] is None:
        cat_filter = ""
    else:
        cat_filter = f"AND products.catcode = '{category_names[category]}'"

    # CASE turns the Dutch category codes into readable names for the charts
    category_label = """CASE products.catcode
               WHEN 'lux' THEN 'Luxury'
               WHEN 'bio' THEN 'Organic'
               WHEN 'zuv' THEN 'Dairy'
           END"""

    top_products = duckdb.sql(f"""
    SELECT products.proddesc AS product,
           {category_label} AS category,
           ROUND(SUM(lines.linetotal), 2) AS sales
    FROM lines
    JOIN orders ON lines.orderno = orders.orderno
    JOIN products ON lines.prodno = products.prodno
    WHERE MONTH(orders.orderdate) BETWEEN {months[0]} AND {months[1]} {cat_filter}
    GROUP BY product, category
    ORDER BY sales DESC
    """).df()

    cat_month = duckdb.sql(f"""
    SELECT MONTH(orders.orderdate) AS month,
           {category_label} AS category,
           ROUND(SUM(lines.linetotal), 2) AS sales
    FROM lines
    JOIN orders ON lines.orderno = orders.orderno
    JOIN products ON lines.prodno = products.prodno
    WHERE TRUE {cat_filter}
    GROUP BY month, category
    ORDER BY month, category
    """).df()

    period = f"{MONTH_LIST[months[0] - 1]}–{MONTH_LIST[months[1] - 1]}"
    top = top_products.iloc[0]
    by_category = top_products.groupby("category")["sales"].sum().sort_values(ascending=False)
    best_month = cat_month.groupby("month")["sales"].sum().idxmax()

    c1, c2, c3, c4 = st.columns(4)
    card_metric(c1, "q5_total", f"Sales {period}", f"€{top_products['sales'].sum():,.2f}")
    card_metric(c2, "q5_product", "Top product", top["product"], note=euro(top["sales"]))
    card_metric(c3, "q5_category", "Top category", by_category.index[0], note=euro(by_category.iloc[0]))
    card_metric(c4, "q5_month", "Best month (all years)", MONTH_LIST[int(best_month) - 1])

    product_bars = alt.Chart(top_products).mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5).encode(
        x=alt.X("sales:Q", title="Sales (€)"),
        y=alt.Y("product:N", sort=list(top_products["product"]), title=None, axis=alt.Axis(labelLimit=300)),
        color=alt.Color("category:N", scale=CATEGORY_COLORS, title="Category"),
        tooltip=[alt.Tooltip("product:N", title="Product"),
                 alt.Tooltip("category:N", title="Category"),
                 alt.Tooltip("sales:Q", title="Sales (€)", format=EURO)]
    )
    product_labels = product_bars.mark_text(align="left", dx=4, color="#252423").encode(
        text=alt.Text("sales:Q", format=",.0f"), color=alt.value("#252423")
    )

    month_lines = alt.Chart(cat_month).mark_line(
        point=alt.OverlayMarkDef(size=50, filled=True), strokeWidth=3, interpolate="monotone"
    ).encode(
        x=alt.X("month:O", title=None, axis=alt.Axis(labelAngle=0, labelExpr=MONTH_NAMES)),
        y=alt.Y("sales:Q", title="Sales (€)"),
        color=alt.Color("category:N", scale=CATEGORY_COLORS, title="Category"),
        tooltip=[alt.Tooltip("month:O", title="Month"),
                 alt.Tooltip("category:N", title="Category"),
                 alt.Tooltip("sales:Q", title="Sales (€)", format=EURO)]
    )

    col1, col2 = st.columns(2)
    card_chart(col1, "q5_products", (product_bars + product_labels).properties(
        title=f"Sales per product, {period} (€)", height=380))
    card_chart(col2, "q5_months", month_lines.properties(
        title="Sales per month per category, all years (€)", height=380))


# ---------- Show the page chosen in the sidebar ----------
if page.startswith("1"):
    question_1()
elif page.startswith("2"):
    question_2()
elif page.startswith("3"):
    question_3()
elif page.startswith("4"):
    question_4()
else:
    question_5()

st.sidebar.divider()
st.sidebar.caption("Data: CustomerSales, 2017–2019")


