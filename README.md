# Zippto Night Owl: are late-night orders making or losing money?

Answer: losing. -₹21.52 per night order since launch. See [REPORT.md](REPORT.md).

Live dashboard: [Open Zippto Night Owl Dashboard](https://zippto-night-owl-pallavi.streamlit.app/)

## Files
- `sql/01_clean.sql` cleaning, `sql/02_questions.sql` the 12 questions
- `run_pipeline.py`, `experiment.py`, `forecast.py`, `build_report.py`
- `app.py` Streamlit dashboard (reads `outputs/orders.parquet`)
- `outputs/` answer table, data quality, economics, experiment, forecast

## Run
Put the dataset CSVs and `cost_sheet.json` in `data/`, then:

    pip install -r requirements.txt
    python run_pipeline.py && python experiment.py && python forecast.py && python build_report.py
    streamlit run app.py
