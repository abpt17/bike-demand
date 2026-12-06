# Presentation notes (5 minutes)

## 0:00-0:30 The problem

Picture the operations team at Capital Bikeshare in Washington. At 8 am some stations are empty and others are so full you can't dock. Bikes also need repairs, ideally not when everyone wants one. I took two years of hourly rental data, 2011 and 2012, about 17,400 hours and 3.29 million rides, and asked two things: when do people ride, and can we predict it?

## 0:30-2:00 Three patterns, one chart each

**Hourly rides, working days vs weekends.** Working days have two sharp peaks: 8:00 with 477 rides per hour on average, and 17:00 with 525. Weekends have one broad hump that peaks at 13:00. What surprised me was the daily total. A typical working day had 4,748 rides and a typical weekend day 4,601, so weekends don't need fewer bikes. They need them at other times, and probably in other places.

**Casual vs registered.** The rush-hour peaks are almost all members. Casual riders are only 18.8% of rides overall, but 31.7% on weekends and holidays, and about half of all casual rides happen on those days. That's who a membership offer should target.

**Weather.** Light rain or snow cuts demand by 46% compared with clear weather. I worried this was just rain falling at night, so I checked daytime working hours on their own, and it's still about half. Winter averages 111 rides an hour against 236 in summer, and the whole service grew 65% from 2011 to 2012.

## 2:00-3:00 The model in plain words

I trained on everything up to the end of August 2012 and tested on September to December, so the model never saw the future. The rule of thumb, "the usual average for this hour and type of day", is off by about 95 rides per hour. My random forest is off by about 48, roughly half. Hour of day is the input it relies on most, followed by temperature and whether it's a working day.

Where it goes wrong: Christmas Eve, the Friday after Thanksgiving, Veterans Day, and the evening right after Hurricane Sandy. It also guesses low most of the time, because the service kept growing.

(If someone asks: plain linear regression was slightly worse than the baseline on MAE, because it can't tell 8 am on a Monday from 8 am on a Saturday. Adding hour × working-day terms fixed that.)

## 3:00-4:00 Live demo

Run `streamlit run app.py`.

1. Point at the KPI cards, then untick 2011 in the sidebar and watch them change.
2. In the predictor, leave the date on Wednesday 11 July 2012, 8 am, clear, 20 °C. Read out the number.
3. Switch to light rain and push humidity to 90%. The prediction drops a lot. In the notebook the same switch took a 22 °C weekday 8 am from 686 to 340. That's the kind of number a manager can staff around.
4. Change the date to a Sunday and the hour to 2 pm to show the weekend pattern.
5. Show the caption under the predictor: "feels like" is simplified and dates stop at 2012.

## 4:00-5:00 Recommendations and limitations

1. Get bikes to the commuter stations before 7:00 and 16:00 on working days, and do maintenance in the early hours. 4 am is the quietest hour, with 6 rides across the whole system on average.
2. Put membership offers in front of casual riders on weekend afternoons at the leisure stations.
3. Plan with the predictor and the weather forecast: in the notebook a rainy weekday 8 am came out at about half of a clear one (340 vs 686). Keep a manual list of special days where it shouldn't be trusted.

Limitations: the data is from 2011-2012 and one city. 165 hours are missing; about half are single night hours and most of the rest are on storm days. There's no station-level data, and all of this is association, not cause. Next I'd add a calendar of holiday eves and events, and station-level trips.
