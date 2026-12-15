# Power BI report

This folder has the data model, the measures and the theme. The `.pbix` file itself is not here yet: Power BI Desktop has to create it on Windows. These steps take about 20 minutes.

1. **Load.** Get data > Text/CSV, and load the four files in `data/`. Set `ride_date` to Date in both `fact_rides` and `dim_date`.
2. **Relate.** In Model view, join `fact_rides` to `dim_date` on `ride_date`, to `dim_hour` on `hour`, and to `dim_vehicle` on `vehicle_type`. All are many-to-one with a single filter direction. Mark `dim_date` as the date table.
3. **Sort.** Sort `month` by `month_no`, `weekday` by `weekday_no`, and `vehicle_type` by `sort_order`.
4. **Measures.** Add the measures from `measures.dax`.
5. **Theme.** View > Themes > Browse, and pick `theme.json`.
6. **Build the page.**

| Visual | Fields |
|---|---|
| 5 cards | Bookings, Completed Rides, Completion Rate, Revenue, Average Fare |
| Slicers | `dim_date[month]`, `dim_vehicle[vehicle_type]` |
| Column chart | `dim_hour[label]`, Bookings |
| Line chart | `dim_date[month]`, Revenue |
| Bar chart | `dim_vehicle[vehicle_type]`, Revenue |
| Bar chart | `cancel_reason`, Bookings (filter out blanks) |
| Matrix | `weekday` by `hour`, Bookings, with a colour scale |

**Check it.** With no slicer selected the cards must read 50,000 bookings, 34,255 completed rides, 68.5% completion and ₹51,31,531 revenue. If they do not, a relationship is wrong.
