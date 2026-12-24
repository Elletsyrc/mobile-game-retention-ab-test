# Did the update keep players around longer?
A mobile game A/B test: A (old) vs B (update), using bootstrapping.

## Run
    pip install -r requirements.txt
    python data_generator.py
    streamlit run app.py

## Method
- Main measure: day-7 retention. Second: day-1. Chosen before looking at results.
- Smallest gain that matters: 1 percentage point.
- 10,000 bootstrap resamples, 95% percentile interval.
- Keep: interval above zero and gain at least 1 point. Drop: interval entirely below 1 point. Otherwise: collect more data.

## Data
All included data is made up. The Cookie Cats dataset (Kaggle) also imports (gate_30 = A, gate_40 = B); check its license before uploading it.
