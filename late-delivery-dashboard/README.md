# Late Delivery Dashboard

**Question:** Do late deliveries lead to bad reviews, and where should the company act first?

**Tools:** SQL (SQLite), Power BI, and a small Python script that runs the SQL

**Data:** [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
Real orders from Brazil; sales are in Brazilian Real (R$).

## What I found

Based on 96,203 delivered orders, January 2017 to August 2018.

| Finding | Number |
|---|---|
| Orders delivered late | 6,531 (6.8%) |
| Average rating, on time vs late | 4.29 vs 2.27 |
| Orders rated 2 or below, on time vs late | 9.2% vs 62.4% |
| Late % in Rio de Janeiro (RJ) vs São Paulo (SP) | 12.1% vs 4.5% |
| Late orders that came from just 3 months (Nov 2017, Feb and Mar 2018) | 48%, from 22% of orders |

**Recommendation**
1. **Start with Rio de Janeiro.** Ceará (CE) has a slightly higher late percentage, but RJ has about
   8 times as many late orders. If RJ matched SP's rate, there would be about 940 fewer late orders.
2. **Find out what went wrong in those 3 months.** November 2017 was the busiest month (it includes
   Black Friday), but February and March 2018 were not unusually busy, so order volume alone does not explain it.

**Limit:** The data shows late orders have lower ratings. It does not prove that lateness is the only cause.

## Run the SQL

1. Download the dataset from Kaggle and put these 4 files in a folder called `data`:
   `olist_orders_dataset.csv`, `olist_customers_dataset.csv`,
   `olist_order_items_dataset.csv`, `olist_order_reviews_dataset.csv`
2. Run `pip install pandas`, then `python run_sql.py`.

This creates `data/orders_clean.csv` and prints the answers.

- `sql/01_clean_data.sql` joins the 4 tables into one row per order
- `sql/02_analysis.sql` answers 5 business questions

## Open the ready-made dashboard

You need Power BI Desktop (free, Windows).

1. Create the folder `C:\Projects` and put `orders_clean.csv` in it.
2. Open `powerbi/LateDelivery.pbip`.
3. Click **Refresh** to load the data. If Power BI asks for permission to read the file, allow it.
4. If your file is in another folder, go to **Transform data > Edit parameters** and change `DataFile`.
5. Compare it with the preview pictures below and with the check numbers in Step 6.

The file passed Microsoft's published format checks, but it was created without Power BI Desktop.
If it does not open, build the dashboard with the steps below.

![Page 1 preview](preview_page1.png)
![Page 2 preview](preview_page2.png)

## Or build it yourself (best for learning)

### Step 1: Load the data
1. **Home > Get data > Text/CSV**, choose `orders_clean.csv`, then click **Transform Data**.
2. Check the types: the three date columns are **Date**, `order_value` and `review_score` are
   **Decimal number**, `delivery_days` is **Whole number**.
3. Click **Close & Apply**.

### Step 2: Add one column
In **Table view**, choose **New column**:

```DAX
Month = FORMAT(orders_clean[order_date], "YYYY-MM")
```

### Step 3: Add six measures
Choose **New measure** for each one:

```DAX
Total Orders = COUNTROWS(orders_clean)
```
```DAX
Late Orders = CALCULATE([Total Orders], orders_clean[delivery_status] = "Late")
```
```DAX
Late % = DIVIDE([Late Orders], [Total Orders])
```
```DAX
Average Rating = AVERAGE(orders_clean[review_score])
```
```DAX
Bad Review % =
DIVIDE(
    CALCULATE(COUNT(orders_clean[review_score]), orders_clean[review_score] <= 2),
    COUNT(orders_clean[review_score])
)
```
```DAX
Total Sales = SUM(orders_clean[order_value])
```

Format `Late %` and `Bad Review %` as percentages with 1 decimal, and `Average Rating` with 2 decimals.

### Step 4: Page 1, "Overview"

| Visual | Fields |
|---|---|
| 4 cards across the top | Total Orders, Late %, Average Rating, Total Sales |
| Line chart | X-axis: `Month`, Y-axis: `Late %` (sort by Month, ascending) |
| Column chart | X-axis: `delivery_status`, Y-axis: `Average Rating` |
| Slicer | `state_code` |

Chart titles: "Late deliveries peaked in March 2018" and "Late orders get much lower ratings".

### Step 5: Page 2, "Where to act"

| Visual | Fields |
|---|---|
| Bar chart 1 | Y-axis: `state_code`, X-axis: `Late %` |
| Bar chart 2 | Y-axis: `state_code`, X-axis: `Late Orders` |
| Table | `state_code`, Total Orders, Late Orders, Late %, Average Rating, Bad Review % |
| Text box | The two recommendations above |

On all three visuals, use the Filters pane to show only states where `Total Orders` is at least 1000.
In small states, a few late orders can change the percentage a lot.

### Step 6: Check your numbers
With no slicer selected, the cards should show about **96,203** orders, **6.8%** late,
**4.16** rating and **13.18M** sales. If not, check the column types and filters.
