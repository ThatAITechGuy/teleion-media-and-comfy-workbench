# Which comparison would you use?

A September report can say sales or visits fell from August while showing a gain from last September. A hotel campaign planner should check both. These are national lodging counts with no campaign assignment data.

## Measured result

For year-round hotels in Iceland, September 2026 had 561,757 guest nights. This was 14.14% below August’s 654,304 but 3.26% above the 544,038 in September 2025. October’s directions also disagreed. In November both measures fell. Dividing each total by the month’s calendar days changes the size of the September decline to 11.28%.

Across January 2018 through November 2026, 50 of 107 months had a month-over-month change and a year-over-year change of opposite signs. The analogous count for daily averages was 55 of 107. Excluding a comparison whenever its month or either baseline fell in March 2020 through December 2022 left 61 comparisons. Of those, 28 changed direction between the two baselines, or 33 using daily averages.

These are overlapping descriptions of one time series. They are not independent trials, general business failure rates or estimates of incremental revenue. Same-month comparisons can still reflect calendar, capacity, currency, demand and other differences. A proper intervention test needs credible comparison regions or assigned exposure and prelaunch trends. The benchmark does not resolve the campaign-specific question.

## Reconciliation

- [Statistics Iceland, hotel nights by region and month, SAM01102](https://px.hagstofa.is/pxen/pxweb/en/Atvinnuvegir/Atvinnuvegir__ferdathjonusta__gisting__1_hotelgistiheimili/SAM01102.px/) supplies the national series and six active regions. The seventh component is a category used only until 2007. Its missing values are not zeros. The unpublished December 2026 entries are excluded.
- [Statistics Iceland, arrivals and nights, SAM01103](https://px.hagstofa.is/pxen/pxweb/en/Atvinnuvegir/Atvinnuvegir__ferdathjonusta__gisting__1_hotelgistiheimili/SAM01103.px/) gives an independent tabulation of total nights for August–November 2024 to 2026. All 12 matched exactly. The regional sums agreed for all 119 available months. The tables draw on related statistics, so the match checks aggregation and selection, not source independence.
- In the [November English release](https://www.statice.is/publications/news-archive/tourism/overnight-stays-in-november-2026/), the first sentence conflicts with the headline and numbers as checked on December 27. [The Icelandic release](https://www.hagstofa.is/utgafur/frettasafn/ferdathjonusta/gistinaetur-i-november-2026/) reports a decrease. The tables show a drop from 362,826 to 352,394, or 2.8752%. We use the table values. [September’s earlier release](https://www.statice.is/publications/news-archive/tourism/overnight-stays-in-september-2026/) reported an initial 3.0% year-over-year increase. The table snapshot works out to about 3.26%. Keep the source edition with the figure.

## Reproduce offline

Run `python3 compare.py` from a writable copy of this directory. The standard-library script validates the two stored responses and writes comparison.csv and summary.json. Sign comparisons use exact counts before rounding. In the included queries the month is calendar month, citizenship is total, geography is all regions, and the second query selects overnight stays. There is no web request in the script. The two request JSONs and endpoint URLs document how the read-only public data were selected. The API metadata uses a far-future placeholder. The public table displayed December 18, 2026 as the latest update when consulted.

**Data credit.** Underlying public data © Statistics Iceland, tables SAM01102 and SAM01103, retrieved December 27, 2026 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [Statistics Iceland open data terms](https://statice.is/publications/open-data-access/). The 2026 figures are preliminary. The extracts, changes, sign counts, interpretation, visualizations and checks in this study are our work.
