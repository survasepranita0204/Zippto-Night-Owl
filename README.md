# Zippto Night Owl

An analysis of late-night grocery delivery economics and the free-delivery experiment. Night orders are those placed from 00:00 to before 04:00 IST. The launch window starts on 28 September 2026.

## Findings

- 316,981 cleaned delivered orders across all 16 weeks.
- Since launch, 29,343 of 173,726 orders were at night (16.89%).
- Contribution per order was -₹21.52 at night and ₹97.17 during the day. Hyderabad had the lowest night contribution per order at -₹52.14.
- Free delivery increased night orders per assigned user by 14.85%, while variable margin per assigned user decreased by ₹12.48. The experiment measure excludes fixed store costs.

## Project files

- [Notebook](notebook/experiment_analysis.ipynb)
- [SQL setup](sql/zippto_raw_setup.sql) and [analysis queries](sql/zippto_analysis.sql)
- [Business report](reports/zippto_night_owl_report.pdf) and [CFO memo](reports/zippto_cfo_memo.pdf)
- [Streamlit app](streamlit_public/app.py) and [dashboard instructions](streamlit_public/README.md)

## Dashboard

[Open the live dashboard](https://zippto-night-owl-umkj6smfjnbmauemsikn5s.streamlit.app/)

### Dashboard preview

![Zippto Night Owl executive overview](docs/screenshots/overview.png)

Run locally from the repository root with

```text
python -m pip install -r streamlit_public/requirements.txt
python -m streamlit run streamlit_public/app.py
```

For Streamlit Community Cloud, select this repository and branch `main`, and set the main file path to `streamlit_public/app.py`.

## Reproduce the analysis

Download the [original v1.1 dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip). The notebook reads the original ZIP from Downloads when exactly one matching file is present. Otherwise, set the environment variable `ZIPTTO_DATASET_ZIP` to its full path. Install pandas, NumPy, SciPy and Jupyter in the notebook environment, then run all cells. The notebook exports aggregated summaries to its working directory.

The SQL files target MySQL 8.0. Run the raw setup first, import the original orders and experiment assignment CSVs as described there, then run the analysis SQL.

## Definitions

Net GMV subtracts refunds from GMV. The supplied cost sheet defines revenue as 22% of GMV after discounts plus delivery fees. Contribution subtracts rider and packaging costs and, for night orders, allocated store-night costs. Repeat rate counts distinct night customers with at least two night orders in the selected period.
