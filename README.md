# Bike-Sharing Demand Analysis & Forecasting

Predicting hourly bike rentals from time and weather data, plus an exploration of when and why people ride.

Repository: https://github.com/abpt17/bike-demand

## Data

Bike Sharing Dataset from the UCI Machine Learning Repository [1], collected from Capital Bikeshare, Washington D.C., 2011-2012, and first published by Fanaee-T and Gama [2]. Check the licence on the dataset page before reusing the data.

`data/hour.csv` has 17,379 hourly rows. Two full years would be 17,544 hours, so 165 are missing. About half of those are single night hours, and most of the rest fall on storm days, Hurricane Sandy (29-30 Oct 2012) being the biggest gap.

## Project structure

```
bike-demand/
  data/hour.csv, day.csv, Readme.txt   original download (not edited)
  data/bikes_clean.csv                 cleaned data, written by the notebook
  notebooks/bike_analysis.ipynb        cleaning, EDA and models (run top to bottom)
  notebooks/bike_model.joblib          saved random forest, written by the notebook
  figures/                             charts saved by the notebook, used in the report
  app.py                               Streamlit dashboard
  report.pdf  (report.docx)            short report
  presentation_notes.md                notes for the 5-minute talk
```

## How to run

```
pip install -r requirements.txt
jupyter notebook notebooks/bike_analysis.ipynb
streamlit run app.py
```

Run the notebook from inside `notebooks/` (Jupyter does that by default). It reads `../data/hour.csv`, or `hour.csv` next to the notebook if you're on Colab, and writes `data/bikes_clean.csv`, `notebooks/bike_model.joblib` and the charts in `figures/`. The app finds its files relative to `app.py`, so `streamlit run app.py` works from the project folder.

I saved the model with scikit-learn 1.9.1, which is why that version is pinned. With another version, rerun the notebook and it saves a fresh model in under a minute.

## Results

Trained on 1 Jan 2011 to 31 Aug 2012 (14,491 hours), tested on 1 Sep to 31 Dec 2012 (2,888 hours). The split is by date, not random.

| Model | MAE | RMSE | R2 |
|---|---|---|---|
| Baseline (average for hour × working day) | 94.8 | 138.5 | 0.59 |
| Linear regression (one-hot) | 97.3 | 132.3 | 0.63 |
| Linear regression + hour × working day | 76.2 | 103.0 | 0.78 |
| **Random forest (200 trees)** | **48.1** | **73.5** | **0.89** |
| Extra: hist gradient boosting | 43.9 | 67.0 | 0.91 |

The random forest is off by about 48 rides per hour on average, 49% less than the baseline. Models are built with scikit-learn [7]; the main model is a random forest [8]. Plain linear regression came out slightly worse than the baseline on MAE. It can't tell that 8 am looks completely different on a working day and a Saturday, and once I added hour × working-day terms it beat the baseline. Gradient boosting did best of everything I tried, but the dashboard sticks with the random forest from the main part of the notebook.

## Key findings

- 3.29 million rides over two years, 4,504 a day on average. 2012 had 64.9% more rides than 2011, and every month of 2012 beat the same month of 2011.
- Working days peak at 8:00 (477 rides per hour) and 17:00 (525). Weekends have one broad peak at 13:00 (373). Daily totals are close (median 4,748 vs 4,601), so the real difference is timing.
- Members make the commuter peaks. Casual riders are 18.8% of all rides but 31.7% on weekends and holidays, and 51.1% of casual rides happen on those days.
- Light rain or snow cuts demand by 46% compared with clear weather (based on 1,419 hours). Demand rises with temperature up to about 34 °C and then drops.
- Hour of day is the forest's most important input. The worst errors are on special days (Christmas Eve, the Friday after Thanksgiving, Veterans Day, the evening after Sandy) and in rain.

## Dashboard

`app.py` has filters for year, season and day type, four KPI cards, charts by hour, weather, rider type and day, and a what-if predictor. In the predictor you pick a date (2011-2012), and the app works out weekday, month, season, year and the holiday flag the same way the dataset does. You then set hour, weather, temperature, humidity and wind. It shows a note when the selection includes missing hours. One simplification: "feels like" temperature is set equal to the temperature.

## Limitations

- The data is from 2011-2012 and one city. Riding habits have probably shifted since, so the numbers may not carry over.
- 165 hours are missing. About half are single night hours, and most of the rest are on storm days, so the worst weather is under-represented.
- No station-level data, so I can't say which stations run empty.
- The forest under-predicts a growing service (trees can't extrapolate a trend) and knows nothing about holiday eves or events.
- Association, not causation.

## References

1. Fanaee-T H. Bike sharing [dataset]. UCI Machine Learning Repository; 2013 [cited 2026 Dec 6]. Available from: https://doi.org/10.24432/C5W894
2. Fanaee-T H, Gama J. Event labeling combining ensemble detectors and background knowledge. Prog Artif Intell. 2014;2(2-3):113-27.
3. McKinney W. Data structures for statistical computing in Python. In: van der Walt S, Millman J, editors. Proceedings of the 9th Python in Science Conference; 2010; Austin, TX. p. 56-61.
4. Hunter JD. Matplotlib: a 2D graphics environment. Comput Sci Eng. 2007;9(3):90-5.
5. Waskom ML. seaborn: statistical data visualization. J Open Source Softw. 2021;6(60):3021.
6. Mann HB, Whitney DR. On a test of whether one of two random variables is stochastically larger than the other. Ann Math Stat. 1947;18(1):50-60.
7. Pedregosa F, Varoquaux G, Gramfort A, Michel V, Thirion B, Grisel O, et al. Scikit-learn: machine learning in Python. J Mach Learn Res. 2011;12:2825-30.
8. Breiman L. Random forests. Mach Learn. 2001;45(1):5-32.
9. Streamlit. Streamlit documentation [Internet]. Snowflake Inc.; [cited 2026 Dec 6]. Available from: https://docs.streamlit.io
