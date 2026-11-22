# HK Housing Atlas: A Dashboard Report

**A three-stage decision dashboard for Hong Kong's private housing market**

*Report date: 22 November 2026 · Data snapshot: 2026-Q4 (RVD to September 2026) · Persona runs: 22 November 2026*

## Contents

1. [Objective](#1-objective)
2. [The app at a glance](#2-the-app-at-a-glance)
3. [Layout and navigation](#3-layout-and-navigation)
4. [The decision workflow](#4-the-decision-workflow)
5. [The brief and the budget engine](#5-the-brief-and-the-budget-engine)
6. [Stage 1 — Market pulse](#6-stage-1--market-pulse)
7. [Stage 2 — District explorer](#7-stage-2--district-explorer)
8. [Stage 3 — Shortlist](#8-stage-3--shortlist)
9. [Two walkthroughs in the driver's seat](#9-two-walkthroughs-in-the-drivers-seat)
10. [Why the visualisations work](#10-why-the-visualisations-work)
11. [Insights at each stage](#11-insights-at-each-stage)
12. [Limitations](#12-limitations)
13. [Conclusion](#13-conclusion)
14. [Appendix: sources and reproduction](#14-appendix-sources-and-reproduction)

---

## 1. Objective

The HK Housing Atlas answers one of the most consequential and least structured questions a Hong Kong household faces: **should I rent or buy, in which district, and which estates should I actually visit?** The answer depends on income, savings, the size of home needed, mortgage rates, the market cycle, and what each district offers in return for its price. Most property sites answer a narrower question — "what is for sale?" — and leave the household to assemble the rest.

This app is built as a **three-stage decision journey** rather than a listings catalogue:

1. **Market pulse** — is now a sensible moment, and is renting or buying the better fit?
2. **District explorer** — which of Hong Kong's 18 districts can I afford, and what do I give up by choosing one?
3. **Shortlist** — which estates in that district match my brief, and what does my budget actually buy?

The dashboard combines official territory-wide statistics — Rating and Valuation Department (RVD) price, rent and yield indices; Hong Kong Monetary Authority (HKMA) mortgage rates; Census and Statistics Department (C&SD) household income; Land Registry sales counts; Home Affairs Department (HAD) district boundaries — with estate-level transaction history and a current snapshot of sale and rental listings. The objective is to turn that mixture into a **personal, auditable decision**: a shortlist of estates to visit and a clear statement of what the budget can and cannot reach.

Success, as the app defines it, is not "find the cheapest flat". It is that the user can explain **why** they chose a tenure path, **which** districts sit inside their budget, **what** they trade off in each, and **which** estates are worth a viewing — with a number behind every claim.

## 2. The app at a glance

![Welcome page](app-report/stephen-buyer-01-home.png)

The welcome page frames the journey in three cards — *Market pulse*, *District explorer*, *Shortlist* — each with a dashboard screenshot, the question it answers, a short description and its filter set, joined by translucent accent arrows. The hero carries the QR code and the primary call to action, and the same call to action repeats at the foot of the page so the journey can start without scrolling back up. On stages 1–3 the stepper in the top bar moves between stages, and the rail appears from stage 1 onward.

Three design ideas hold the app together.

**One shared brief.** The left-hand rail — household income, flat size, tenure path, deposit, mortgage rate, loan term, DSR cap or rent-to-income cap, and the selected district — is the single source of truth for every stage. Change the income and the ceiling, the district ranking, the shortlist and the budget-buying chart all move together. The path control is live from the first load: Buy is shown until a choice is made, and stages 2 and 3 render the buy variant until then. The brief is also mirrored into the URL, so a copied link reopens the same journey.

**A fork, not a filter.** Choosing **Buy** or **Rent** does not merely relabel the charts. Buyers get a mortgage ceiling, sale prices, yields, quartile history and a price-trend view; tenants get a rent cap, rent levels, rent movement, a rent-to-income trend and a district rent distribution. The same three stages, seen through two genuinely different analytical lenses.

**Overview, then filter, then detail.** Stage 1 is the territory-wide overview; stage 2 narrows to 18 districts and one selected district; stage 3 narrows to estates and individual listings. This is the familiar information-seeking sequence — overview first, zoom and filter, details on demand — implemented as a guided journey rather than a set of disconnected dashboards.

The result is a dashboard that behaves like a decision aid: each stage asks one question, presents the evidence for it, and hands the user a smaller problem for the next stage.

## 3. Layout and navigation

![Stage 1 with the brief rail and the decision panel](app-report/stephen-buyer-02-market.png)

The desktop layout is a fixed-height grid designed to keep the whole stage on one screen.

- **Top bar (48 px).** Brand, the three-stage stepper (Market → Districts → Shortlist), the data as-of date (**Last updated September 2026**) and the **How to use** button that opens the guide drawer.
- **Brief rail (232 px).** A **Your brief** header that summarises path, income, flat size and district; then the path control (Buy/Rent), household income (exact input plus slider), flat size (200–800 ft²), the tenure-specific budget controls, a summary of the maximum price or rent, the district selector with a live shortlist count, and **Reset brief**.
- **Stage header.** An eyebrow ("Stage 2 · District explorer"), the stage question as the title, a one-line explanation, the stage filters and a **Next** call to action that carries the brief forward — on stage 2 it reads the destination back, e.g. *Next: shortlist in Central and Western*.
- **KPI strip (six cells).** The numbers a user should read first: market indices and yield spread at stage 1; median, selected district, comparison, affordability count, listings and transactions at stage 2; matching estates, median price or rent, cheapest, best yield, median age and transactions at stage 3.
- **Bento grid.** Panels of different sizes share the remaining height; charts fill their cells and resize with the window. On stage 2 the map, the most-traded-estate box plot and the ranking share the top row; budget fit, gross yield and the trend share the second.

The one-screen guarantee is deliberate. At 1360 × 735 the stage measures exactly the viewport height minus the top bar, with no page scroll; at 1440 × 900 the chart cells grow rather than overflow. Below 1200 px the layout changes character rather than merely shrinking:

- the stepper moves onto its own full-width row under the brand;
- the rail folds to a one-line summary — *Your brief · Rent · HK$60,000/mo · 600 ft² · Sha Tin* — behind a circular chevron; the inputs collapse from 566 px to 51 px, and the open/closed choice survives stage navigation (session storage);
- the KPI strip drops to two columns and the panels stack in one column, so pages scroll (a 390 × 844 stage runs 1,353–1,933 px tall);
- every stage ends with a full-width **next-step button** (44 px), so on a phone the flow continues without scrolling back to the header CTA.

Below 900 px the welcome cards stack and the journey arrows are hidden; the welcome page keeps the same end-of-page button. Above 1200 px the stepper sits inline, the rail is a fixed 232 px column, the end-of-page button is hidden and the stage fits the viewport.

Two transparency features are worth noting. Every chart carries a **?** button that opens a data note explaining what the chart is, its sources and how it is processed. The **How to use** drawer explains the three stages and the rent/buy choice, defines key terms, and links to the full Methods page. The interface is therefore self-documenting: a lay reader can interrogate a number without leaving the journey.

Navigation preserves the brief. The stepper, the Next buttons and the browser back button all keep the URL state; **Reset brief** clears it and returns to the welcome page, leaving stages 2 and 3 open on the buy variant. The interface is light-only; there is no stored theme.

![The journey on a phone](app-report/mobile-03-explore.png)

## 4. The decision workflow

The journey is best understood as a funnel with three feedback loops.

| # | Question the user is asking | Where it is answered | What the user does |
|---|---|---|---|
| 1 | What can my household afford? | Brief rail | Sets income, flat size and, later, the mortgage or rent terms |
| 2 | What is the market doing? | Stage 1 charts and KPIs | Reads the cycle, yield spread and buy-vs-rent gap |
| 3 | Should I rent or buy? | Stage 1 decision panel | Chooses **I'll buy** or **I'll rent** |
| 4 | What is my affordability rule? | Rail summary | Adjusts deposit, rate, term, DSR or RTI until the ceiling is credible |
| 5 | Which districts can I afford? | Stage 2 budget fit and map | Sorts districts by monthly cost against the ceiling or cap |
| 6 | Which district do I want? | Stage 2 map, ranking, comparison | Clicks a district or bar; sets a comparison district |
| 7 | What do I give up there? | Stage 2 yield, trend, price-vs-rent | Compares price, rent movement, yield and volatility |
| 8 | Which estates fit my brief? | Stage 3 filters and table | Applies age, MTR, transaction and cap filters; sorts |
| 9 | Which estates should I visit? | Stage 3 profile and stars | Opens a profile, reads its market position, stars it |
| 10 | What does my budget actually buy? | Stage 3 scatter and footer | Checks the reachable share and the asking premium |
| 11 | What if I change my mind? | Any stage | Changes path, district or filters; the stages re-render |

Three loops make the workflow forgiving.

- **Change the path.** The rail's Buy/Rent control stays available. Switching re-renders stages 2 and 3 with the other tenure's metrics while keeping the selected district and the shortlist.
- **Change the district.** The stage-2 map, ranking, budget bars and rail selector are all inputs. Clicking the selected district again clears it, which is useful for comparing "all Hong Kong" with a specific area.
- **Change the constraint.** On stage 3, filters are additive constraints. Removing one widens the set immediately; the KPI strip and the table respond together.

The stopping condition is a **visit list plus a budget verdict**: a small set of starred estates whose profile is credible at the chosen flat size, and a scatter that says what share of the current market is actually within reach.

## 5. The brief and the budget engine

The rail is where the abstract question becomes arithmetic.

**Buyers** supply four numbers beyond income and flat size: a deposit percentage, a mortgage rate, a loan term and a DSR cap. The app converts them into a price ceiling:

- the **deposit** is the share of the price paid upfront; a 50% deposit means the loan is the other 50%;
- the **mortgage rate** is the annual interest rate on the loan;
- the **loan term** is the repayment period in years;
- the **DSR cap** (debt servicing ratio) is the maximum share of monthly household income that the mortgage payment may consume.

The app computes the largest loan whose monthly payment fits the DSR cap at that rate and term, then divides by the loan fraction to get the maximum price. It also computes the payment at that ceiling and the payment after a **+200 basis point** rate rise — a stress test two percentage points above the current rate. Stephen's rail, for example, shows a HK$28.79M maximum price, a HK$75,000 monthly payment and a HK$91,660 stressed payment.

**Tenants** supply a rent-to-income (RTI) cap instead. The maximum rent is simply income × cap: HK$60,000 × 40% = HK$24,000 for the Fernandes family. The rail states this figure plainly and notes that it is based on current estate rents only — modelled rent history is not used for budgets.

The rail summary is the user's affordability contract. Everything downstream — the district ranking, the budget-fit bars, the shortlist filter, the "what your budget buys" lines — is derived from it. Changing a single input re-derives the whole journey, which is why the app feels like a model rather than a set of pages.

### The terms, in plain language

| Term | What it means | In this app |
|---|---|---|
| **Mortgage rate** | The annual interest rate on a home loan. Higher rates mean a larger monthly payment for the same loan, so a lower affordable price. | Stephen uses 3.88%; the market proxy is 3.97%. |
| **Deposit / LTV** | The share of the purchase price paid upfront. The loan-to-value ratio (LTV) is the rest. A 50% deposit means a 50% loan. | Stephen: 50% deposit on a HK$28.79M ceiling. |
| **Loan term** | The number of years over which the loan is repaid. Longer terms lower the monthly payment but increase total interest. | Stephen: 25 years. |
| **DSR** | Debt servicing ratio: monthly mortgage payment ÷ monthly household income. A 50% cap means the payment may not exceed half of income. | Stephen: 50% of HK$150,000 = HK$75,000. |
| **HIBOR** | Hong Kong Interbank Offered Rate: the rate banks charge each other for short-term Hong Kong dollars. It floats. | The H-plan proxy is 1-month HIBOR + 1.3 percentage points. |
| **H-plan** | A mortgage priced off HIBOR plus a spread. It falls when interbank rates fall and rises when they rise. | The app plots the H-plan proxy as the "effective" rate line. |
| **BLR / prime rate** | Best Lending Rate: the benchmark rate banks use for prime-based lending. | The P-plan proxy is BLR − 2.5 percentage points. |
| **P-plan** | A mortgage priced off the prime rate. It is typically more stable than an H-plan. | Plotted alongside the H-plan as a second benchmark. |
| **Basis point (bp)** | One hundredth of a percentage point. 200 bp = 2 percentage points. | The +200 bp stress test raises the rate by 2 points. |
| **Saleable area / ft²** | The floor area inside a flat, in square feet, used as the unit of comparison. | The brief's flat size drives every per-district price and rent. |
| **$/ft² (psf)** | Price or rent divided by saleable area. It lets a 400 ft² flat and a 700 ft² flat be compared on the same scale. | Stage 2 and 3 prices are all quoted per ft². |
| **Gross yield** | Annual rent ÷ purchase price, before running costs. A 3% yield means HK$30,000 of annual rent for a HK$1M flat. | The app uses 12 × monthly rent/ft² ÷ sale price/ft². |
| **RTI** | Rent-to-income ratio: monthly rent ÷ monthly household income. A 40% cap means rent may not exceed 40% of income. | Fernandes: 40% of HK$60,000 = HK$24,000. |
| **RVD classes A–E** | Official saleable-area bands for private domestic property: A <40 m², B 40–69.9 m², C 70–99.9 m², D 100–159.9 m², E ≥160 m². In ft², roughly A <431, B 431–752, C 753–1,075, D 1,076–1,721, E ≥1,722. | The default 500 ft² and both persona flats (600 and 700 ft²) fall in class B. |
| **Index (2019 = 100)** | A relative level, not a dollar amount. 88.8 means 11.2% below the 2019 level; 109.2 means 9.2% above it. | Both RVD series are rebased so price and rent share one scale. |
| **YoY** | Year-on-year change: the latest value compared with the same month a year earlier. | Price +11.0%, rent +5.3%. |
| **Median** | The middle value when all observations are sorted. Less distorted by a few extreme flats than an average. | District prices and rents are volume-weighted medians. |
| **Quartile / percentile** | Quartiles split a distribution into four parts (Q1 = 25th percentile, Q3 = 75th). The interquartile range is the middle half. p10 and p90 are the 10th and 90th percentiles. | The estate profile shows a quartile range; the rent profile shows p10–p90. |
| **Asking premium** | The gap between asking prices and transaction-based values. +15.8% means asking levels are about 16% above recent transaction levels. | Shown in the stage-3 scatter footer. |
| **Transaction volume** | The number of deals in the latest quarter. A liquidity and evidence indicator, not a price. | A table column and a stage-2 bubble-size variable. |
| **MTR walk** | The walking time to the nearest MTR station, in minutes. | A stage-3 filter and table column. |
| **Ceiling / cap / in budget** | The maximum price or rent implied by the brief. "In budget" means a district or estate whose cost at the chosen flat size is at or below that limit. | The budget-fit chart and the shortlist filter. |

## 6. Stage 1 — Market pulse

**Purpose.** Stage 1 sets the context and forces the tenure decision. It asks plainly: *Do you want to be a buyer or a tenant?* It answers with three decades of price and rent history, the relationship between rental yield and mortgage rates, the monthly cost of buying versus renting the same flat, and three plain-language signals.

**Filters.** The index window (5 years, 10 years, or all years from 1993); the RVD property class (All, or A–E); and the Buy/Rent choice in the decision panel or the rail. The class filter controls the market series rather than the user's flat: both persona flats (600 and 700 ft²) fall in class B (40–69.9 m²), but it is the flat-size slider that scales every per-district price and rent. Class B is therefore a reasonable segment view for both households, while All keeps the whole private market in view.

**The four panels.**

1. **Price and rent indices.** The RVD price and rental indices, rebased to 2019 = 100 so the two lines share a scale, defaulting to the last ten years (September 2016 – August 2026). Six major policy and rate events are marked with dashed lines. Reading it is a matter of slope and gap: which line is rising faster, where the lines cross, and what happened around the marked events. In this snapshot the price index is **88.8 (+11.0% year on year)** and the rent index is **109.2 (+5.3%)**. Prices remain below their 2019 level, but they are rising faster than rents.
2. **Yield versus effective mortgage rate.** Gross rental yield is plotted against two mortgage benchmarks: the H-plan proxy (1-month HIBOR + 1.3 points) and the P-plan proxy (best lending rate − 2.5 points). The shaded band is the gap between yield and the H-plan. When the yield line is below the mortgage line, the rent on a flat does not cover the interest on a typical loan — a negative-carry signal for an investor, and a useful reference for an owner comparing the cost of owning with the rent they would otherwise pay. Here the yield is **2.86%** against a **3.97%** effective rate, a spread of **−1.11 points**.
3. **Buy vs rent, same flat.** The 18-district median monthly rent and mortgage payment for **the brief's flat size**, from 2001 to 2025, using the brief's deposit, rate and term, with the latest panel quarter marked. The footer states the **last crossover** — the interpolated point where the two lines meet — with the exact loan terms used: *Last crossover 2023 at 700 ft² · 50% deposit · 25-yr loan at 3.875%* for Stephen, and *2025 at 600 ft² · 30% deposit · 30-yr loan at 4.2%* for the Fernandes family. The two monthly-cost KPIs follow the same basis: **HK$22,645 payment against HK$30,038 rent** at Stephen's 700 ft², and **HK$25,508 against HK$25,747** at the family's 600 ft².
4. **Buy or Rent?** Three signals translate the charts into a decision: whether prices are rising faster than rents; whether borrowing costs more than the yield; and whether buying or renting costs more per month **for the user's flat size and mortgage terms**. The third signal is the personal one. For Stephen's 700 ft² at the territory median, buying costs **HK$25,122** a month against **HK$31,850** to rent; for the Fernandes family's 600 ft², buying costs **HK$28,298** against **HK$27,300** to rent. The same market produces opposite monthly-cost answers at different sizes and terms. The panel then offers the choice that sets the rest of the journey, with a subtitle that says what to do next and a footer that reminds the reader the monthly cost uses the latest district medians at their size.

**Why it works.** Stage 1 is a genuine overview: two long series, one spread, one monthly comparison and three signals. The event markers give the cycle a narrative; the class and window filters let a user test whether the story is specific to their segment; the personal monthly-cost signal prevents the territory-wide comparison from becoming an abstract macro lecture. Because the buy-vs-rent lines and their KPIs are rebuilt from the brief rather than a fixed 500 ft² benchmark, the stage stays honest when the user changes size, deposit, rate or term — the crossover moves with them. It is also honest about its role: the signals are descriptive, and the choice remains the user's.

## 7. Stage 2 — District explorer

**Purpose.** Stage 2 localises the decision. It asks: *Where do you plan to buy?* (or *Where do you plan to rent?*) — and what do you give up there? It compares all 18 districts on the metric the user chooses, under the ceiling or cap from the brief, and lets the user select a district for the next stage.

**Filters.** The map metric (Sale $/ft², Price YoY, Yield for buyers; Rent $/ft², Rent YoY, Yield for tenants); the quarter (2018-Q1 to 2026-Q4); the **In budget** toggle; and a comparison district.

**The panels.**

- **Choropleth map.** The selected metric for one quarter on the 18 District Council boundaries, land-only so the sea is excluded. Levels use quantile breaks, which spread the 18 districts across the colour ramp instead of letting one expensive outlier flatten the rest; year-on-year changes use a diverging scale centred on zero. Clicking a district selects it; clicking again clears it. The legend states the metric range and notes that grey means no data (with **In budget** on, districts outside the budget are greyed out as well).
- **Most-traded estates.** A box plot of the five estates with the most transactions in the selected district, one box per estate. The box spans the interquartile range (Q1–Q3) of each estate's quarterly average sale $/ft² history; the centre line is the median and the whiskers are the minimum and maximum. This is the stage's volatility and liquidity view: a long box means the estate's price has ranged widely; a short box means it has been stable.
- **Ranking.** All 18 districts as horizontal bars, sorted on the same metric and quarter as the map, coloured by region — **blue Island, red Kowloon, green New Territories**. The selected district is outlined; the comparison district is chosen in the header. Clicking a bar sets the comparison, and tooltips add the price or rent at the user's flat size and the income required at their settings.
- **Can I afford to buy/rent here?** All 18 districts sorted by the monthly price or rent of the user's flat size, against the ceiling or cap. Bars are green inside the limit, amber within 10% of it, and grey outside; buyers also see a dashed line for the +200 bp stressed ceiling. Clicking a bar selects the district. The footer states how many of the 18 are inside.
- **Gross yield (buyers only).** The selected district's gross yield against the 18-district median since 2018, with the median as a dashed reference. This is where a buyer can see whether an affordable district is also an income-producing one.
- **Trend / Price vs rent.** The selected district and comparison district against the Hong Kong median, with a toggle. In **Trend** mode, buyers see the selected metric over time — price $/ft², price change or yield — while tenants see rent $/ft² plus rent-to-income bars on a right-hand axis, coloured green below the cap, amber from the cap to 100% of income, and red above. In **Price vs rent** mode, districts are plotted as sale $/ft² against rent $/ft², with bubble size scaled by transaction volume and dashed lines for the user's ceiling and rent cap (the cap alone in rent mode).

**Why it works.** The map answers "where", the ranking answers "how does my district compare", the budget fit answers "can I afford it", the box plot answers "is this estate volatile", and the yield and trend panels answer "what do I get for the money". Because the map, ranking and budget fit share the same quarter and the same district panel, they cannot contradict each other. Because the user can select a district from any of them, the stage has no dead end: every view is an input.

The district-level view is a screening tool, and the app is careful to make that useful rather than final. The budget-fit bars use the district's volume-weighted median price or rent. An individual estate can sit well below that median: in Sha Tin the district rent of HK$47/ft² puts a 600 ft² flat at about HK$28,200, outside the Fernandes family's HK$24,000 cap, yet stage 3 finds nine estates at HK$31–40/ft² that fit. The district view says "look here"; the estate view says "these are the exceptions". That two-level design is one of the app's strongest analytical moves.

## 8. Stage 3 — Shortlist

**Purpose.** Stage 3 converts a district into a visit list and checks the budget against the actual market. It asks: *Which estates should you visit — and what does your budget buy?*

**Filters.** The header exposes age band (any, <10, 10–19, 20–39, 40+), MTR walk (any, ≤5, ≤10, >10), minimum transactions (≥1, ≥3, ≥5, ≥10), a budget-cap preset (auto, 4M/6M/8M/12M or none for buyers; 10k/15k/20k or none for tenants) and sort order (value, yield, age, volume). The district comes from the rail. Every filter is a constraint on the estate table; the scatter and the profile respond to the district and cap.

**The three panels.**

- **Estate profile.** Occupying the left column, the profile opens with an **OpenStreetMap locator map** of the selected estate, then six figure cells — price or rent $/ft², gross yield, age, MTR walk, units and latest-quarter transactions. Buyers then see the estate's full-history sale $/ft² distribution: a quartile range from Q1 to Q3, a median line, min–max whiskers, a marker for the latest transaction and the district median for reference. Tenants see the district's current rent distribution (p10–p90, with median and the estate's own rent), plus the cost at the chosen flat size. The footer states the history length or the number of rental listings behind the distribution, and the text gives a plain verdict: *Price at 700 ft² ≈ HK$9,189,600 — within your ceiling.*
- **Shortlist table.** The matching estates, one row each: estate, district, price or rent per ft², gross yield, building age, MTR walk, latest-quarter transactions and a star. Clicking a row opens its profile; clicking the star adds it to the visit list. Up to **50 rows** are rendered with a pinned header; the footer says either *Star an estate to keep it in your shortlist* or *Showing 50 of N; narrow the filters or the cap*. Sorting is the user's lever: by value (cheapest per ft²), yield (income), age, or transaction volume (liquidity).
- **What your budget buys / What your rent buys.** A scatter of current listings in the selected district: saleable area on the x-axis against total asking price (buyers) or monthly rent (tenants) on the y-axis. Green points are within the budget, grey points above it; dashed lines mark the budget and the chosen flat size. The axes are clipped at the 99th percentile of area and total cost, and the subtitle states how many extreme listings were clipped. The footer reports the **reachable share** — the percentage of current listings whose total cost is inside the cap — and, for buyers, the **asking premium** versus transaction values. This is the market-context panel: it answers "what does the current asking market look like at my budget?" rather than "which estate is best?".

**Why it works.** The three panels answer different questions and reinforce one another. The scatter is the market; the table is the filtered candidate set; the profile places one estate within its own history and its district, with a map to show where it is. The star converts analysis into a task list. The KPI strip — matching estates, median price or rent, cheapest, best yield, median age, matching transactions — gives a one-glance summary of the filtered set before the user reads a single row.

The best illustration is the asking premium. In Central and Western, **51% of 2,253 current sale listings** are inside Stephen's ceiling, and the asking median is **+15.8% above transaction levels**. That is not a reason to walk away; it is a negotiating fact. The estate profile supplies the second half: where the estate's latest price sits within its own history and against the district median. Together, the scatter and the profile turn "can I afford it?" into "what is a defensible offer?".

## 9. Two walkthroughs in the driver's seat

The walkthroughs below use the app's persona runner, which drives the real interface — typing into the rail, clicking the choice, selecting districts, applying filters and starring estates — and records each stage. Both runs completed with every panel populated and no console errors. The two households were chosen because they show the app at its best: a buyer whose constraint is preference rather than affordability, and a renter whose constraint is genuinely binding.

### 9.1 Stephen — buying on Hong Kong Island

**The household.** Stephen is 45, earns HK$150,000 a month, wants a 700 ft² flat, has a 50% deposit, expects a 3.88% mortgage over 25 years, and is willing to let the mortgage payment take 50% of income. He is comparing Central and Western with Southern.

**Step 1 — the brief.** Stephen opens the app, starts the journey, sets household income to HK$150,000 and flat size to 700 ft², then chooses **I'll buy** in the decision panel. The rail reveals the mortgage terms, which he sets: 50% deposit, 3.88%, 25 years and DSR 50%. The rail immediately reports a **HK$28.79M maximum price**, a **HK$75,000 monthly payment**, and a **HK$91,660 payment after a +200 bp stress**. The arithmetic is transparent: half the price is paid upfront, the loan is sized so that the payment is half his income, and the stress figure shows what happens if rates rise by two points.

![Stage 1 for Stephen](app-report/stephen-buyer-02-market.png)

**Step 2 — the market.** With the buy path set, Stephen reads the KPI strip: price index 88.8 (+11.0% year on year), rent index 109.2 (+5.3%), gross yield 2.86%, yield minus mortgage −1.11%, median payment HK$22,645 and median rent HK$30,038 at his 700 ft². The decision panel tells him three things: prices are rising faster than rents; borrowing costs more than the yield; and for **his** 700 ft² flat, buying costs HK$25,122 a month versus HK$31,850 to rent. That last signal is the one that matters to him: at his deposit and rate, owning is cheaper month to month than renting the same space at the territory median. The buy path is confirmed.

**Step 3 — the districts.** On stage 2 he keeps the map on Sale $/ft², leaves the quarter at 2026-Q4, and selects Central and Western. The KPI strip reports a Hong Kong median of HK$13,778/ft², his district at **HK$21,461/ft² (rank #2 of 18)**, Southern at HK$22,350/ft², **18 of 18 districts inside his ceiling**, 2,264 sale listings in the district and 247 transactions in the quarter.

![Stage 2 for Stephen](app-report/stephen-buyer-03-explore.png)

The map and ranking show the geography of price: the Island and southern Kowloon are dark, the New Territories light. The budget-fit panel is entirely green — his ceiling is so far above the market that affordability is not the binding constraint. The gross-yield panel shows Central and Western's yield against the 18-district median, and the price trend compares his district with Southern and the Hong Kong median. The conclusion is not "buy anywhere"; it is "the decision is now about yield, liquidity and preference, not affordability".

**Step 4 — the shortlist.** He moves to stage 3, sets **MTR ≤10** and sorts by **yield**. Twenty-five of the district's 88 estates match — a median age of 24 years and 153 transactions in the latest quarter across the set. The table is complete: every row has a price per ft², a yield, an age, a walk time and a transaction count. Smithfield Terrace leads at HK$16,133/ft² and 4.40%, with a 1-minute walk and 9 transactions; HongWay Garden is cheapest at HK$13,128/ft² and 4.30%, with 4 transactions. He stars both.

![Stage 3 for Stephen](app-report/stephen-buyer-04-shortlist.png)

The left panel gives the market context: **51% of 2,253 current sale listings are inside his ceiling**, and **34 extreme listings were clipped** at the 99th percentile so the cloud stays readable. The footer's **asking median +15.8% vs transactions** tells him that the current asking market is priced above recent transaction levels — useful when he makes an offer.

He opens HongWay Garden's profile.

![HongWay Garden profile](app-report/stephen-buyer-05-profile.png)

The profile places the estate on an OpenStreetMap locator centred on Sheung Wan, then says HK$13,128/ft², a 4.30% gross yield, 39 years old, a 3-minute walk, 412 units and 4 transactions in the latest quarter. Its full-history range runs from HK$2,612 to HK$18,442/ft², the latest marker is at HK$13,128, and the district median is HK$21,461. At 700 ft² the estate implies about **HK$9.19M**, comfortably inside his HK$28.79M ceiling. The profile is doing exactly what a viewing list needs: it places one estate against its own history and against the district, so Stephen can see that HongWay is cheap relative to the district — and that its four transactions mean less price evidence than Smithfield's nine.

**What Stephen leaves with.** A yield-sorted list of 25 walkable estates (the top 15 visible at once), two starred candidates, a budget verdict for each at 700 ft², and a market-level asking premium that frames his negotiation. His constraint was never "can I afford it"; the app let him spend his analysis on yield and liquidity instead.

### 9.2 The Fernandes family — renting in Sha Tin

**The household.** A family of four with HK$60,000 a month, looking for 600 ft², willing to spend up to 40% of income on rent. They are comparing Sha Tin with Tai Po and care about age, walkability and a market with enough transactions to trust.

**Step 1 — the brief.** They set household income to HK$60,000 and flat size to 600 ft², then choose **I'll rent** in the decision panel. The rail switches to the tenant variant; they set the RTI cap to 40% and the rail reports a **HK$24,000 maximum rent**. No mortgage inputs appear.

**Step 2 — the market.** The stage-1 KPIs are the same market facts, but the monthly-cost KPIs and the decision panel's signal now use 600 ft²: **HK$28,298 to buy versus HK$27,300 to rent**, and a median payment of HK$25,508 against a median rent of HK$25,747. Renting is marginally cheaper at their size, so the rent path is confirmed.

![Stage 1 for the Fernandes family](app-report/fernandes-renter-02-market.png)

**Step 3 — the districts.** Stage 2 switches to the tenant variant: the map metric is Rent $/ft², the ranking is rent, and the second row has a budget-fit panel and a rent trend instead of the buyer's yield panel. Sha Tin is selected; the KPI strip reports a Hong Kong median of HK$46/ft², **Sha Tin at HK$47/ft² (rank #9)**, Tai Po at HK$43/ft², **7 of 18 districts inside the HK$24,000 cap**, 130 rental listings in the district and 793 transactions.

![Stage 2 for the Fernandes family](app-report/fernandes-renter-03-explore.png)

The budget-fit panel shows the affordability frontier: seven districts are green, the rest grey. Sha Tin's median is above the cap. The rent trend is the tenant-specific panel: rent per ft² on the left axis and the rent-to-income ratio of their 600 ft² flat on the right, with bars coloured green below 40%, amber between 40% and 100%, and red above. At HK$47/ft², their ratio is about 47% — amber — and the history shows how often it has been inside the cap. The district view says Sha Tin is a stretch at the median.

**Step 4 — the shortlist.** On stage 3 they apply **Age 20–39**, **MTR ≤10**, **Txn ≥5** and sort by **value**. Nine of the district's 125 estates survive, at **HK$31–40/ft²** — Villa Oceania (HK$31), Villa Athena (HK$33), Pristine Villa (HK$36), and a cluster at HK$37–38 including Vista Paradiso, The Waterside, Marbella, Royal Ascot and Monte Vista. The table's median is HK$37/ft². They star Villa Oceania and Villa Athena.

![Stage 3 for the Fernandes family](app-report/fernandes-renter-04-shortlist.png)

The right-hand panel is the check on the district view: **5% of 130 current rental listings are inside their cap**, and 3 extreme listings were clipped. The market is mostly above their budget — but the estate-level filter has found the exceptions. The KPI strip summarises the filtered set: median HK$37/ft², cheapest HK$31/ft² (Villa Oceania), best yield 4.00% (Monte Vista), median age 28 and 78 matching transactions. The district rent distribution on Villa Athena's profile runs from HK$33 to HK$59/ft² at the 10th–90th percentiles; the estate's own HK$33 sits at the 10th percentile, well below the district median.

They star Villa Athena and open its profile.

![Villa Athena profile](app-report/fernandes-renter-05-profile.png)

Villa Athena is HK$33/ft², a 3.50% gross yield, 32 years old, a 7-minute walk, 1,064 units and 6 transactions. At 600 ft² the implied rent is **HK$19,800**, inside their HK$24,000 cap — a rent-to-income ratio of 33%, with about HK$4,200 of headroom.

**What the family leaves with.** Nine affordable estates, a clear cheapest option in Villa Oceania and a second-place Villa Athena with more headroom, a profile that places the chosen estate below the district median, and a budget verdict at their exact flat size. The district median said "Sha Tin is a stretch"; the estate list said "these nine are not". That is the drill-down doing real work.

### 9.3 What the two walkthroughs show

| | Stephen (buy) | Fernandes family (rent) |
|---|---|---|
| Brief | HK$150k, 700 ft², 50% deposit, 3.88%, 25 yrs, DSR 50% | HK$60k, 600 ft², RTI 40% |
| Affordability rule | HK$28.79M ceiling; HK$75,000 payment; HK$91,660 stressed | HK$24,000 rent cap |
| Stage 1 monthly signal | Buying cheaper: HK$25,122 vs HK$31,850 per month | Renting cheaper: HK$27,300 vs HK$28,298 per month |
| Stage 1 KPIs at the brief's size | HK$22,645 payment vs HK$30,038 rent (700 ft²) | HK$25,508 payment vs HK$25,747 rent (600 ft²) |
| Stage 2 | Central and Western at HK$21,461/ft² (rank #2); 18/18 affordable; 2,264 sale listings | Sha Tin at HK$47/ft² (rank #9); 7/18 affordable; 130 rental listings |
| Stage 3 | 25 estates after MTR ≤10, sorted by yield | 9 estates after age/MTR/transaction filters, sorted by value |
| Market context | 51% of 2,253 listings in budget; asking +15.8% vs transactions | 5% of 130 listings in budget |
| Profile | HongWay Garden: HK$13,128/ft², 4.30%, HK$9.19M at 700 ft² | Villa Athena: HK$33/ft², 3.50%, HK$19,800 at 600 ft² |
| Binding constraint | Preference, yield and liquidity | Rent cap and unit size |

The contrast is the point. The app does not produce a single "correct" answer; it produces a defensible answer for a specific household. The same market, the same three stages and the same data produce a buyer who is choosing between yields and a renter who is choosing between nine estates that fit under a cap.

### 9.4 The same journey on a phone

The desktop report above is the reference view, but the journey is also walked at 390 × 844 to check the narrow layout. The walkthrough uses the tenant path — Sha Tin, HK$60,000, 600 ft², RTI 40% — and was captured with the same persona runner.

![Stage 1 on a phone](app-report/mobile-02-market.png)

The rail is open by default and folds to one line — *Your brief · Rent · HK$60,000/mo · 600 ft² · Sha Tin* — behind the chevron; collapsing it takes the rail from 566 px to 51 px and the saved state survives navigation. The stepper sits on its own row, the stage header wraps, the KPIs run two-by-two, and each stage ends with a full-width **Next** button, so the journey continues from the foot of the page.

![Stage 3 on a phone](app-report/mobile-04-shortlist.png)

The run is not a pixel-for-pixel repeat of section 9.2 — it skips the age filter, so 13 estates match instead of nine, with Villa Oceania and Villa Athena starred. The costs of the narrow layout are honest ones: the stage scrolls (1,353–1,933 px tall at 390 × 844) and the one-screen comparison is lost; the 13 matching estates fit in the table, but its District and Age columns are truncated to make room; and the scatter needs vertical scrolling to read. The app is still usable end to end with no horizontal overflow at any width tested (390, 900, 1200 px), and no console errors in the mobile run.

## 10. Why the visualisations work

The app succeeds because each visualisation is tied to a question, an encoding and an action.

| Question | Visual | Encoding | What to look for | Decision it supports |
|---|---|---|---|---|
| Is the cycle turning? | Price and rent indices | Two lines on a shared 2019 = 100 scale, with event markers | Slope, gap between lines, crossings, behaviour around events | Timing and tenure |
| Does rent cover the mortgage? | Yield vs effective mortgage | Yield line against two rate lines, plus a shaded spread | Sign and size of the spread | Investor cash flow; owner comparison |
| Is buying cheaper than renting this month? | Buy vs rent, same flat | Two lines rebuilt at the brief's size and loan terms, with an interpolated crossover marker | Which line is higher; where they cross | Tenure choice |
| Which districts can I afford? | Budget-fit bars | Length/position against the ceiling or cap; green/amber/grey | Bar position relative to the dashed limit | Shortlist of districts |
| Where are prices or rents high? | Ranking | Length, sorted order, region colour | Order and relative bar length | Trade-off between location and cost |
| Which estate is volatile? | Most-traded estates box plot | Box (Q1–Q3), median, whiskers | Box length and whisker span | Risk and timing |
| Which estates fit my brief? | Shortlist table | Columns, sort, filters | Price/rent per ft², yield, age, MTR, transactions | Visit list |
| Is the asking price fair? | Scatter footer and estate profile | Position within a distribution; premium versus transactions | Percentile, premium, distance from district median | Offer range |
| Where is the estate? | Locator map in the profile | Point on an OpenStreetMap basemap | Walking distance to the station and the surrounding streets | Whether a viewing is worth the trip |
| What does my budget buy? | Listings scatter | Area vs total cost, budget and size lines, colour | Density inside the budget line; reachable share | Expectations and negotiation |

Several properties make this work.

**Coordinated multiple views.** The rail is shared; the district selection propagates to the map, ranking, budget fit, yield and trend; the comparison district is consistent across panels; the shortlist filters propagate to the table and the KPI strip. The user does not have to reconcile panels that used different quarters, metrics or district selections.

**Appropriate encodings.** Time series use position and slope; rankings use length; the map uses colour for level and a diverging scale for change; the box plot uses position and spread; the scatter uses position and colour; the profile uses position on a distribution and a point on a map. The encodings match the comparison the user is being asked to make.

**Direct manipulation.** Clicking a district, a bar or a map polygon selects it; clicking the selected district clears it; the In-budget toggle applies the budget lens; the star turns a row into a task; the data-note button explains the method; the rail chevron folds the brief away when the charts need the width. The interface rewards exploration because every view is also an input.

**Progressive disclosure.** The KPI strip gives the headline; the panels give the evidence; the profile gives the detail; the data notes give the method. A user who wants only the answer can stop at the KPIs; a user who wants to audit it can open the note.

**Hypothesis support.** The panels are arranged so that a question can be turned into a test:

- *"If the yield is below the mortgage rate, renting may be cheaper than owning for cash flow."* Check the yield spread and the monthly-cost signal.
- *"If the district median is above my cap but some estates are below it, the district is a screen, not a verdict."* Check the budget-fit bar, then the estate table. The Fernandes family is the worked example: nine estates at HK$31–40/ft² under a district median of HK$47/ft².
- *"If an estate's latest price is near the top of its own history, the negotiating range is thin; if it is near the bottom, there may be room."* Check the quartile range and the latest marker. HongWay's latest sits below its historical maximum and far below the district median.
- *"If the asking premium is large, transactions are the better reference for an offer."* Check the scatter footer. Stephen's +15.8% is the prompt.
- *"If the box plot is wide, the estate's price is volatile; if transaction counts are thin, the price evidence is weak."* Check the stage-2 box plot and the stage-3 transaction column.

The app does not answer these questions automatically, but it puts the evidence for each one in the same place as the decision it informs. That is the essence of a good analytical dashboard.

## 11. Insights at each stage

**Stage 1 — the market.** Prices are 11.2% below their 2019 level but rising at 11.0% year on year; rents are 9.2% above 2019 and rising at 5.3%. Rents have repriced faster than prices over the cycle, and the current yield (2.86%) sits below the effective mortgage rate (3.97%), so a landlord's rent does not cover the interest on a typical loan. The monthly buy-vs-rent comparison is almost a dead heat at the territory median — at 600 ft², HK$25,508 to buy against HK$25,747 to rent — but it is not a dead heat for every household: at 700 ft² with a 50% deposit, Stephen's monthly cost of buying is well below renting (HK$25,122 against HK$31,850); at 600 ft² with default terms, the Fernandes family's cost of buying is slightly above renting. The crossover moves with the brief too — 2023 for Stephen's loan terms, 2025 for the family's default ones. The market sets the context; the brief decides the answer.

**Stage 2 — the districts.** The affordability frontier is wide. For Stephen, all 18 districts are inside the ceiling, so the district stage is about yield and preference; Central and Western is the second most expensive district at HK$21,461/ft², and Southern is marginally more expensive at HK$22,350. For the Fernandes family, only 7 of 18 districts are inside the HK$24,000 cap, and Sha Tin's median (HK$47/ft²) is outside it. The map and ranking make the geography of that trade-off immediate: the Island and southern Kowloon are expensive, the New Territories cheaper, and the budget-fit bars translate the pattern into a count. The stage's most useful lesson is that district medians and estate prices are different objects: a district can be outside the cap while individual estates within it are inside.

**Stage 3 — the estates.** In Central and Western, 25 walkable estates match Stephen's brief after the MTR filter; yields range from 2.7% to 4.4%, prices from HK$13,128 to HK$29,015/ft², and the median matching estate is HK$22,162/ft². Just over half of the current sale market is inside his ceiling, and the asking premium of 15.8% says the market is priced above recent transactions. In Sha Tin, nine estates survive the family's filters; rents range from HK$31 to HK$40/ft², and Villa Athena's HK$33 implies HK$19,800 at 600 ft² — 33% of income, well below the 40% cap. The profile places Villa Athena below the district median and within the district's p10–p90 rent range, which is exactly the headroom a renter needs.

## 12. Limitations

**Data and method.**

- The current listings are **asking prices**, not transactions. Trends and yields use transaction-based estate data where available, but the "what your budget buys" panel describes the asking market.
- District rent history before the latest quarter is **modelled** from the RVD rental index, holding each district's rent relativity fixed. It is a transparent approximation, not observed district rent history.
- District price and rent series are **estate-based**, not a random sample of the housing stock. Coverage varies by district, and quarterly panels can move when the estate mix changes.
- The listing snapshot is **current**, not a historical panel, and its coverage is uneven: Central and Western has roughly 3,180 listing records, while Kwun Tong has 20 and Wong Tai Sin 9. In thin districts, the stage-3 scatter is based on very few points and should not be read as a market-wide distribution.
- MTR walking time and building age are missing for many estates. Only 3,543 of 12,013 estates state an MTR walk time (461 of the 1,337 latest-quarter estates); in Central and Western 36 of 88 estates have one, and in Sha Tin 54 of 125. Selecting an MTR or age filter excludes estates with unknown values, which can shrink a shortlist sharply.
- Affordability uses **household income** and the user's chosen flat size; it assumes a single flat and excludes stamp duty, legal and agency fees, management fees, vacancy and taxes. It is not a cash-flow model.
- The map uses a **2001 land mask**; reclamation after 2001 is not shown, and very small islands may be simplified away.
- Cells with fewer than three estates, or fewer than ten transactions, are suppressed or flagged as provisional. Relationships shown are associations, not causal estimates, and nothing in the app is investment advice.

**Interface and interaction.**

- The shortlist is **session-only**. Stars disappear on reload even though the brief is saved in the URL and the rail says "Saved in the URL"; only the brief, not the visit list, is shareable.
- An empty shortlist is a dead end: the table says "No matching estates" and the profile says "Click a row to profile an estate" when there is no row to click. There is no suggestion to relax a filter, raise the cap or try a cheaper district.
- In the "what your budget buys" scatter, above-budget points are drawn in a very light grey at 50% opacity; when nothing is in budget, the panel can look empty rather than "nothing is affordable".
- Long district names are truncated in the shortlist table ("Central an…") and on the ranking axis ("Central and We…"); on a phone the table also truncates the Age column.
- The locator map's basemap labels follow OpenStreetMap's data and show Chinese place names alongside English ones.
- Several encodings are **colour-only** — region colours and the green/amber/grey budget status — which is less accessible to colour-blind users.
- Shortlist rows and map polygons are mouse-clickable but not keyboard-focusable.
- The dense three-stage layout is designed for a desktop viewport. Below 1200 px the rail folds and the panels stack, so the journey still works on a phone, but the one-screen comparison is lost and the scatter must be scrolled.

## 13. Conclusion

The HK Housing Atlas turns a sprawling housing decision into a sequence of answerable questions. It starts with the market cycle and the tenure choice, narrows to 18 districts under a personal affordability rule, and ends with a filtered estate list and a statement of what the budget buys. The shared brief, the genuine rent/buy fork, the coordinated views and the data notes are the qualities that make it more than a charts page: they let a household move from "what is happening?" to "what can I afford?" to "what should I visit?" without losing the thread.

The two walkthroughs show the range. Stephen's journey is about yield, liquidity and negotiation because affordability is not binding; the Fernandes family's journey is about finding the nine estates that fit under a hard cap. The app handles both with the same three stages and the same data, and in both cases the answer is traceable to a number the user can see.

## 14. Appendix: sources and reproduction

**Data sources.**

| Source | Role |
|---|---|
| [Rating and Valuation Department](https://www.rvd.gov.hk/en/publications/property_market_statistics.html) | Price, rent and yield indices; sale counts; completions |
| [Hong Kong Monetary Authority](https://www.hkma.gov.hk/eng/data-publications-and-research/data-and-statistics/monthly-statistical-bulletin/) | Mortgage survey, HIBOR and best lending rate |
| [Census and Statistics Department](https://www.censtatd.gov.hk/en/web_table.html?id=130-06806) | Median household income and household size by district |
| [Land Registry](https://data.gov.hk/en-data/dataset/hk-lr-data4-landreg) | Monthly sale counts and consideration |
| [Home Affairs Department](https://data.gov.hk/en-data/dataset/hk-had-json1-hong-kong-administrative-boundaries) | 18 district boundaries, clipped to land |
| [Squarefoot](https://www.squarefoot.com.hk/) | Current listings and estate-level quarterly price series |
| [OpenStreetMap](https://www.openstreetmap.org/) | Basemap tiles for the district and estate locator maps |

**Persona runs.** The walkthroughs were generated with the repository's persona runner on 22 November 2026 against the running app at 1440 × 900, using `scripts/persona-run/scenarios/report-personas.json`; the mobile section uses `scripts/persona-run/scenarios/report-mobile.json` at 390 × 844.

```powershell
node scripts/persona-run/drive.cjs scripts/persona-run/scenarios/report-personas.json --out scripts/persona-run/runs/2026-11-22-report
node scripts/persona-run/drive.cjs scripts/persona-run/scenarios/report-mobile.json --out scripts/persona-run/runs/2026-11-22-mobile

# the desktop captures and report.json in this document were then copied from the first run
Copy-Item scripts/persona-run/runs/2026-11-22-report/*.png docs/app-report/ -Force
Copy-Item scripts/persona-run/runs/2026-11-22-report/report.json docs/app-report/report.json -Force
```

The captured evidence — KPIs, rail text, panel text, table rows, filters, layout measurements and console errors — is in `docs/app-report/report.json`. Both desktop personas and the mobile persona completed with zero console errors and every stage populated; the desktop stages measured `scrollHeight = 852` in a 900 px viewport (the stage area below the 48 px top bar), and the mobile stages measured no horizontal overflow (390 px wide). The raw output of both runs is kept under `scripts/persona-run/runs/2026-11-22-report/` and `scripts/persona-run/runs/2026-11-22-mobile/`, so each figure in this report can be checked against its recorded KPI, panel text or table row.

**Snapshot.** The dashboard is a current snapshot: RVD data to September 2026, district panels for 2026-Q4, and a listing crawl from October 2026. Counts and rankings will change when the data is rebuilt.
