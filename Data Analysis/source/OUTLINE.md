# Outline of the Data Analysis folder

Style: ../../source/STYLE.md (same chapter shape, hints, solutions, voice). Python blocks here use ```ml (venv .tools/da: pandas 3, matplotlib, seaborn, plotly, duckdb, openpyxl, statsmodels, pandera, formulas, sqlalchemy; no network). ```dash runs Streamlit and takes screenshots.
Check: `../../source/.tools/venv/bin/python build.py <numpy|pandas|da> --check --part=N`
Data: `from riyamart import saaf, ganda, bikri` (shared lib in da-1-role.md, da book only). Tables grahak, saaman, orders, items. Label-like columns: `haal`, repeat purchase.
The ML book (chapters 11-14, 16-21) teaches a short version of these topics for ML: do not copy it; these books go deeper, from an analyst's view.

# numpy (NumPy: Data ka tez dimaag)
## Part 1: Array ki neev  (numpy-1-neev.md)
1. NumPy kyun -- list vs array, install, ndarray, speed idea (steps, not timings), memory
2. Array banana aur pehchanna -- array, zeros, arange, linspace, shape, ndim, dtype, astype, overflow, float precision, nan/inf
3. Chunna -- index, slice, step, fancy index, boolean mask, view vs copy
4. Shape badlo -- reshape, -1, ravel, transpose, concatenate, stack, split, newaxis
5. Hisaab ek saath -- ufunc, vectorization, axis, sum/mean/std/percentile, nan functions, cumsum, where, select
## Part 2: Asli kaam  (numpy-2-kaam.md)
6. Broadcasting -- rules, shape errors, normalize rows/columns
7. Sort, dhoondo, gino -- sort, argsort, argmax, unique counts, searchsorted, isin, top-k, bincount, histogram
8. Random aur simulation -- default_rng, seed, distributions, choice, shuffle, Monte Carlo, bootstrap
9. Matrix ka ganit -- @, dot, inverse, solve, least squares, distance matrix
10. Tez, files, aur pandas se dosti -- loops vs vector, memory layout idea, npy/npz, loadtxt, datetime64, to/from pandas, common errors, 25 interview questions with answers
Project 1: Class ke marks ka machine (no pandas). Project 2 (Final): Cricket simulation report. End with Aage kya?
# pandas (Pandas: Data ka asli auzaar)
## Part 1: Pehli mulaqat  (pandas-1-neev.md)
1. Series aur DataFrame -- index, columns, dtypes, from dict/list, head, info, describe, shape
2. Files padho aur likho -- read_csv options (sep, encoding, dtype, parse_dates, na_values, usecols, chunksize), Excel sheets, JSON, Parquet, SQL, to_*
3. Chunna -- [], loc, iloc, at, boolean, query, isin, between, sort, nlargest
4. Column banao, badlo -- assign, map, apply (and when not), where, cut, qcut, rename, drop, Copy-on-Write, chained assignment
## Part 2: Safai  (pandas-2-safai.md)
5. Khaali khaane -- NaN/NA, isna, dropna, fillna, ffill, interpolate, fill per group
6. Dohraav aur galat type -- duplicates, to_numeric, to_datetime, category, string dtype, memory
7. Text -- .str methods, regex extract, split, contains, clean names
8. Tareekh -- dt, Timedelta, resample, rolling, shift, pct_change, time zone, business days
## Part 3: Jodna aur ginna  (pandas-3-jod.md)
9. Groupby -- agg, named agg, transform, filter, multiple keys, size vs count, observed
10. Merge, join, concat -- left/inner/outer/anti, validate, indicator, row explosion, merge_asof
11. Pivot aur melt -- pivot_table, crosstab, stack/unstack, tidy data, MultiIndex
12. Window -- rank, cumsum per group, rolling per group, top N per group, first/last, streaks
## Part 4: Pro  (pandas-4-pro.md)
13. Graph seedhe pandas se -- plot, styling tables, quick looks
14. Tez aur bada data -- vectorize, category, chunks, Parquet, pyarrow, when DuckDB or Polars
15. Saaf code aur test -- method chaining, pipe, functions, assert_frame_equal, pandera, common errors and warnings
16. Interview: 30 sawaal -- typical pandas interview tasks with small data
Projects 1-4, the last is final: "Kiraya aur kharcha report" from raw files to a formatted Excel. End with Aage kya?
# da (Data Analyst: Zero se Naukri tak)
## Part 1: Role aur soch  (da-1-role.md; the opening section with riyamart.py exists: add before it "Is book ko kaise padhein", install and `## Study Plan` with {{TICKS}})
1. Data analyst karta kya hai -- analyst vs BI vs business analyst vs data scientist vs data engineer, a real day, what Indian job posts ask for in 2026 (sources), levels
2. Sawaal se faisle tak -- business question, metric, KPI, metric tree, guardrail, hypothesis, analysis plan, stakeholder questions
3. Data ko pehchano -- structured/unstructured, numeric/categorical/ordinal/date/id/text, grain, primary/foreign key, data dictionary, feature vs label vs id: detecting them by hand and by a small script, leakage in one line
4. Statistics jitni roz chahiye -- mean/median, spread, percentile, skew, weighted average, percentage vs percentage point, Simpson's paradox, sample vs population
## Part 2: Excel  (da-2-excel.md) formulas written with openpyxl and computed with the `formulas` package where it supports them; others shown norun and said so
5. Excel ki neev -- tables, references ($), SUMIFS, COUNTIFS, AVERAGEIFS, IF, IFERROR, text and date functions, data validation
6. Dhoondna aur naye formula -- XLOOKUP, VLOOKUP, INDEX/MATCH, FILTER, UNIQUE, SORT, LET, dynamic arrays
7. Pivot, chart, conditional formatting -- pivot table, slicer, calculated field, chart choice, formatting rules
8. Power Query aur Excel dashboard -- import folder, unpivot, merge, refresh, layout, Copilot/Python in Excel (what it is), openpyxl/xlsxwriter report made by code
## Part 3: SQL  (da-3-sql.md) run with DuckDB on riyamart tables in ```ml blocks
9. SELECT se GROUP BY -- where, order, limit, case, null, group, having, order of execution
10. JOIN aur CTE -- inner/left/anti, row explosion, subquery, CTE, union
11. Window functions -- row_number, rank, lag/lead, running total, moving average, percent of total, ntile, qualify
12. Analyst ke pakke pattern -- cohort retention, funnel, RFM, MoM/YoY growth, top N per group, gaps and islands, dedupe
13. SQL se safai, dialects aur interview -- date functions, casts, data checks, MySQL/PostgreSQL/BigQuery/Snowflake differences, slow query basics, 20 interview questions with answers
## Part 4: Data lana aur saaf karna  (da-4-safai.md)
14. Data padhna -- CSV, Excel, JSON, Parquet, database, API (local FastAPI), HTML table/web scraping rules, encodings
15. Pehli jaanch: profiling -- shape, types, missing, unique, ranges, duplicates, a reusable profile function, data quality dimensions
16. Safai 1 -- names, types, missing (MCAR/MAR/MNAR in plain words), duplicates, categories
17. Safai 2 -- text, dates in two formats, currency, units, outliers (IQR, business rules), fuzzy names
18. Jodna, jaanchna, pipeline -- joins with checks, reconciliation, pandera, cleaning log, idempotent script, tests
## Part 5: EDA aur statistics  (da-5-eda.md)
19. EDA 1: ek column -- distributions, histogram, box, bar, summary, transformations
20. EDA 2: do aur zyada column -- scatter, correlation and its traps, grouped, heatmap, segment, Simpson
21. Feature aur label dhoondo -- choosing a label for a business question, candidate features, target leakage, class balance, signal checks (group rates, correlation, mutual information, a quick tree), making new features, hand-over to ML
22. Samay ka data -- trend, seasonality, moving average, YoY, simple forecast with a baseline, incomplete month trap
23. Farak asli hai? -- confidence interval, hypothesis test, p-value, t-test, chi-square, A/B test, sample size, practical vs statistical
24. Regression se samjhao -- simple/multiple linear regression, coefficients, R2, logistic idea, assumptions, cause vs correlation
## Part 6: Data dikhana  (da-6-viz.md)
25. Sahi chart chuno -- comparison/trend/share/relation/distribution, bar/line/scatter/heatmap, when not pie, colour, accessibility
26. Matplotlib aur Seaborn -- figure/axes, labels, annotate, subplots, seaborn plots, saving, style function
27. Plotly: hilne wale chart -- plotly express, hover, facets, HTML export, choropleth idea
28. Kahani sunao -- title as message, highlight, before/after bad charts, truncated axis, report structure, exec summary, presenting
## Part 7: Dashboards  (da-7-dashboard.md)
29. Dashboard ka design -- audience, KPI cards, layout, filters, questions first, mistakes, wireframe, testing with users
30. Streamlit dashboard -- layout, widgets, caching, session state, charts, multi-page, tests, deploy options
31. Power BI 1 -- Desktop, Service, get data, Power Query (M), star schema, relationships, date table, import vs DirectQuery
32. Power BI 2: DAX -- measure vs column, filter context, CALCULATE, time intelligence, variables, common measures; same numbers checked in pandas; row-level security, refresh, publish, Copilot
33. Tableau, Looker Studio aur Metabase -- LOD, calculated fields, what differs, choosing, semantic layer, licences in plain words
## Part 8: Asli naukri  (da-8-naukri.md)
34. Business ke metric -- ecommerce, SaaS, marketing, finance, product, operations: AOV, CAC, LTV, churn, retention, ROAS, conversion, margin, NPS with formulas and code
35. "Bikri kyun giri?": root cause -- decomposition, price/volume/mix, segment drill, checklist, on riyamart 2026 fall
36. AI ke saath analyst -- LLM for SQL, cleaning, explaining; how to check; privacy; text-to-SQL risks; what AI does not do
37. Report apne aap -- scheduled script, email/Excel/HTML report, logging, alerts, dbt and warehouse ideas, git for analysts
38. Bharosa aur kanoon -- privacy, PII masking, DPDP Act (India), ethics, documentation, versioned metrics
39. Portfolio, resume, LinkedIn -- 3 projects, README, dashboard links, resume lines with numbers, Naukri/LinkedIn search, certifications (PL-300 and others), first 90 days
40. Interview -- SQL, Excel, Python, stats, case, take-home, guesstimate, behaviour: questions with answers
Projects 1-8, last (Final): Riya Mart ka poora analysis: raw files to clean data, SQL, EDA, test, dashboard, report and presentation. Then `## Data Analyst Dictionary` and `## Aage kya?`.
