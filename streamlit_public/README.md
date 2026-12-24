# Zippto Night Owl Dashboard

Six interactive pages covering executive overview, unit economics, service and retention, experiment analysis, data quality and a bonus analysis simulator. The design uses navy, teal, amber and red. Sidebar filters (city, hour band, week, experiment group) apply to the first three pages. The experiment covers the 8-week launch window; data quality covers all 16 weeks. The Bonus Analysis page always reads the full night-order dataset regardless of sidebar filters.

## Pages

| # | Page | Description |
|---|------|-------------|
| 1 | Overview | Executive KPIs, weekly demand, GMV by city, day vs night margin, city → store drill-down |
| 2 | Unit Economics | Night margin by city, day vs night comparison, city × week heatmap, store detail |
| 3 | Service & Retention | On-time delivery, repeat customer mix, weekly repeat trend |
| 4 | Experiment | Free delivery vs control — night frequency, margin per user, effect estimates |
| 5 | Data Quality | Raw-to-clean reconciliation — 340,249 raw rows cleaned to 316,981 delivered orders |
| 6 | Bonus Analysis | Break-even pricing simulator, city-wise simulated margin, cost sensitivity, recommendation |

## Run locally

Install Python 3.11 or 3.12, open a terminal in this folder, then run:

```text
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this folder's contents to a GitHub repository (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** → select your repository, branch and set the main file path to `app.py`.
4. Click **Deploy**. Streamlit Community Cloud installs dependencies from `requirements.txt` automatically.
5. Once deployed, copy the public URL and verify all six pages load correctly before sharing.

> The app has not been deployed automatically by this package. Deploy manually following the steps above.

## Data and definitions

The metrics file is aggregated by city, store, week, hour band and experiment group. It contains no customer IDs or personal keys. Repeat rates use a separate lookup of distinct customers for each filter combination. A day-only filter produces no night customers, so repeat rate is shown as unavailable.

Margin uses 22% of GMV less discounts, plus delivery fees, less rider, packaging and allocated night store costs. Fixed costs are allocated before filtering. The experiment's variable margin excludes fixed store costs and includes all assigned users (including zero-order users). Experiment effects cover the 8-week launch window; data-quality counts cover all 16 weeks.

Night orders in the Bonus Analysis page are derived from the 8-week launch window night-order records in `zippto_public_metrics.csv` using `data[data.hour_band == "Night"].orders.sum()`.

## Bonus Analysis — formulas and assumptions

### Overall simulator

```
combined_margin_per_order =
    (total_night_margin
     + night_orders × extra_net_revenue_per_order
     - total_night_store_cost × (cost_change_pct / 100))
    / night_orders

baseline_break_even_revenue = max(0, −baseline_margin_per_order)
```

### City-wise simulated margin

```
city_sim_mpo =
    city_baseline_mpo
    + extra_net_revenue_per_order
    - (city_night_store_cost × cost_change_pct / 100 / city_night_orders)
```

Each city uses its own verified orders and allocated store costs from the dataset.

### Assumptions

- Demand volume is held constant. Actual demand may respond to price changes (price elasticity is not modelled).
- Fixed costs (rent, management overhead) are excluded from the margin column and are unaffected by the sliders.
- The `store_cost` column is the night-shift share of variable store operating costs, already embedded in the baseline margin.
- Setting both sliders to zero exactly reproduces baseline margins for all cities.

### Slider validation

| Slider | Min | Zero (baseline) | Max |
|--------|-----|-----------------|-----|
| Extra net revenue | ₹0/order → no change | ₹0 | ₹100/order added to margin |
| Store cost change | −30% reduces costs, improves margin | 0% | +30% increases costs, reduces margin |
