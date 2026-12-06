# app.py -> run from the project folder:  streamlit run app.py
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

import datetime as dt

# paths relative to this file, so the app works no matter where it is started from
HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "data" / "bikes_clean.csv"
MODEL_PATH = HERE / "notebooks" / "bike_model.joblib"

# must be the same columns, in the same order, as in the notebook
FEATURES = ["hr", "workingday", "holiday", "weekday", "mnth", "season", "yr",
            "weathersit", "temp_c", "feels_like_c", "humidity_pct", "wind_speed"]
WEATHER_ORDER = ["Clear", "Mist / cloudy", "Light rain / snow", "Heavy rain / storm"]
SEASON_NAMES = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}


def season_for(day):
    """Season code as the dataset uses it: the seasons switch on 21 Mar, 21 Jun, 23 Sep and 21 Dec."""
    md = (day.month, day.day)
    if md >= (12, 21) or md < (3, 21):
        return 1
    if md < (6, 21):
        return 2
    if md < (9, 23):
        return 3
    return 4

st.set_page_config(page_title="Bike-Sharing Demand", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH, parse_dates=["date", "datetime"])


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


bikes, model = load_data(), load_model()

st.title("Bike-Sharing Demand Dashboard")
st.caption("Capital Bikeshare, Washington D.C., 2011-2012. Data: UCI Bike Sharing Dataset (Fanaee-T, 2013).")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
years = st.sidebar.multiselect("Year", [2011, 2012], default=[2011, 2012])
seasons = st.sidebar.multiselect("Season", ["Winter", "Spring", "Summer", "Fall"],
                                 default=["Winter", "Spring", "Summer", "Fall"])
day_types = st.sidebar.multiselect("Day type", ["Working day", "Weekend / holiday"],
                                   default=["Working day", "Weekend / holiday"])

view = bikes[bikes["year"].isin(years) & bikes["season_name"].isin(seasons) & bikes["day_type"].isin(day_types)]
if view.empty:
    st.warning("No data for this selection. Pick at least one year, season and day type.")
    st.stop()

# ---------- KPI cards ----------
daily = view.groupby("date")["cnt"].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total rides", f"{view['cnt'].sum():,}")
c2.metric("Avg rides per day", f"{daily.mean():,.0f}")
c3.metric("Casual share", f"{view['casual'].sum() / view['cnt'].sum():.0%}")
c4.metric("Busiest hour", f"{view.groupby('hr')['cnt'].mean().idxmax()}:00")

# the raw data has 165 hours with no row at all: about half are single night hours and most of the
# rest are on storm days, so warn when the selection includes some
all_hours = pd.date_range(view["date"].min(), view["date"].max() + pd.Timedelta(hours=23), freq="h")
selected_days = set(view["date"].dt.date)
missing = [h for h in all_hours.difference(bikes["datetime"]) if h.date() in selected_days]
if missing:
    sandy = " The biggest gap is Hurricane Sandy (29-30 Oct 2012)." if dt.date(2012, 10, 29) in selected_days else ""
    st.info(f"Note: {len(missing)} hours in this selection have no row in the original file, "
            f"so daily totals on those days are a bit too low.{sandy}")

# ---------- Charts ----------
left, right = st.columns(2)

hourly = view.groupby(["hr", "day_type"])["cnt"].mean().reset_index()
left.plotly_chart(px.line(hourly, x="hr", y="cnt", color="day_type", markers=True,
                          labels={"hr": "Hour of day", "cnt": "Average rides", "day_type": ""},
                          title="Average rides by hour"), width="stretch")

weather = (view.groupby("weather")
           .agg(avg_rides=("cnt", "mean"), hours=("cnt", "size"))
           .reindex(pd.Index([w for w in WEATHER_ORDER if w in set(view["weather"])], name="weather"))
           .reset_index())
weather["label"] = weather["weather"] + "<br>(" + weather["hours"].map("{:,}".format) + " hours)"
right.plotly_chart(px.bar(weather, x="label", y="avg_rides",
                          labels={"label": "", "avg_rides": "Average rides per hour"},
                          title="Average rides per hour by weather (hours of data in brackets)"),
                   width="stretch")

users = view.groupby("hr")[["casual", "registered"]].mean().reset_index()
users = users.melt(id_vars="hr", var_name="rider type", value_name="avg_rides")
left.plotly_chart(px.line(users, x="hr", y="avg_rides", color="rider type", markers=True,
                          labels={"hr": "Hour of day", "avg_rides": "Average rides"},
                          title="Casual vs registered riders by hour"), width="stretch")

trend = daily.reset_index()
right.plotly_chart(px.line(trend, x="date", y="cnt", labels={"date": "", "cnt": "Rides"},
                           title="Daily rides"), width="stretch")

# ---------- What-if predictor ----------
st.subheader("Demand predictor")
st.write("Pick a date, an hour and the weather, and the random forest from the notebook estimates the rides "
         "in that hour. On the Sep-Dec 2012 test period it was off by about 48 rides per hour on average. "
         "It is less reliable around holidays (e.g. Christmas Eve, the day after Thanksgiving) and in light rain.")

holidays = set(bikes.loc[bikes["holiday"] == 1, "date"].dt.date)

a, b, c = st.columns(3)
day = a.date_input("Date", dt.date(2012, 7, 11), min_value=dt.date(2011, 1, 1), max_value=dt.date(2012, 12, 31))
hour = a.slider("Hour", 0, 23, 8)
weekday = (day.weekday() + 1) % 7          # dataset: 0 = Sunday ... 6 = Saturday
is_weekend = weekday in (0, 6)
is_holiday = b.checkbox("Public holiday", value=day in holidays, disabled=is_weekend,
                        help="Ticked automatically for holidays in the data. Weekends can't be holidays here.")
if is_weekend:
    is_holiday = False                     # in the dataset holidays only fall on weekdays
wx = b.selectbox("Weather", [(1, "Clear"), (2, "Mist / cloudy"), (3, "Light rain / snow")],
                 format_func=lambda kv: kv[1])[0]
temp = b.slider("Temperature (C)", -5, 38, 20)
hum = c.slider("Humidity (%)", 0, 100, 60)
wind = c.slider("Wind speed (unscaled 0-67 value; the dataset readme gives no unit)", 0, 45, 13)

working = int(not is_weekend and not is_holiday)
season = season_for(day)

row = pd.DataFrame([{"hr": hour, "workingday": working, "holiday": int(is_holiday),
                     "weekday": weekday, "mnth": day.month, "season": season,
                     "yr": day.year - 2011, "weathersit": wx, "temp_c": temp,
                     "feels_like_c": temp, "humidity_pct": hum, "wind_speed": wind}])[FEATURES]
prediction = int(model.predict(row)[0])

p1, p2 = st.columns([1, 2])
p1.metric("Predicted rides in that hour", f"{prediction:,}")
p2.write(f"{day:%A %d %B %Y}: treated as a **{'working day' if working else 'weekend / holiday'}** "
         f"in **{SEASON_NAMES[season].lower()}**.")
st.caption("Simplifications: 'feels like' temperature is set equal to the temperature, and dates are limited to "
           "2011-2012 because that is all the model has seen. For later years it would most likely under-predict.")
