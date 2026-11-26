
![Logo](app-report/logo_with_text.png)

# Hong Kong Private Housing Guide

**A Practical Data Visualization Dashboard App to guide Buyers and Tenants in HK**


![QR](app-report/qr-visualgroup24.png)

**Visit our app at https://visualgroup24.github.io/ or scan the QR code**

**Highlights:**
- **Our three dashboards constitute a complete user journey.** Each dashboard answers a question. Market pulse: Do you want to be a buyer or a tenant? District explorer: Where do you plan to live? Shortlist: Which estates should you visit? Walking down this funnel, you can make well-informed decisions with solid data in different levels of granularity. 
- **The users can interact with our dashboards based on their financial standing and personal preferences.** You can input your income, expected flat size, deposit/rate/DSR (or RTI cap for tenants) in the brief rail to support an affordability model that updates and filters charts across dashboards. Choosing different paths (buy or rent) changes the visualizations shown to give you tailored decision support. You also have the flexibility to change your path, district or constraints anywhere in the decision process, and charts will update accordingly. 
- **The final product is actionable insight.** In the final shortlist stage, you can filter estates for age, MTR walk, transaction volume and budget cap. you can then inspect estate profiles showing their geographic location and historic price distribution, and pin down an actual visit list. 

*Group No. 24*

|Name|Student ID|Responsible for|
|---|---|---|
| Luo Yuanhao  | 3036806917  |Project proposal; project coordination; agency website crawl for listing information; UX design|
| Liu Yuchang  | 3036791461  |Land Registry and HKMA data extraction; mortgage-rate and financing-cost analysis|
| Lin Zhuoyi   | 3036837681  |RVD time-series extraction and index construction; time-series and rent-price co-movement views|
| Zhang Jiawei | 3036838180  |price-per-sqft dataset construction; map-based views and geocoding|
| Cao Junjia   | 3036790730  |Census income; affordability and yield analyses; MTR walk estimates|


## Contents

1. [Objective](#1-objective)
2. [The app at a glance](#2-the-app-at-a-glance)
3. [The decision workflow](#3-the-decision-workflow)
4. [Two scenarios to simulate real cases](#4-two-scenarios-to-simulate-real-cases)
5. [Why our visualisations work](#5-why-our-visualisations-work)
6. [Limitations](#6-limitations)
7. [Conclusion](#7-conclusion)
8. [Appendix: sources and terminologies](#8-appendix-sources-and-terminologies)

---

## 1. Objective

Our Hong Kong Private Housing Guide answers one of the most important questions a Hong Kong household faces: **should I rent or buy, in which district, and which estates should I actually visit?** The answer depends on income, savings, the size of home needed, mortgage rates, the market cycle, and what each district offers in return for its price. 

Most property sites answer a narrower question — "what is for sale?" — and leave the household to assemble the rest. Our dashboard aims at providing support in the full decision workflow of the user by leveraging effective visualizations to turn data into actionable insight. 

This app is built as a **three-stage decision journey** for a user who intends to find a place to live in Hong Kong:

1. **Market pulse** — Do you want to be a buyer or a tenant?
2. **District explorer** — Where do you plan to live?
3. **Shortlist** — Which estates should you visit?

The dashboard combines official HK statistics — Rating and Valuation Department (RVD) price, rent and yield indices; Hong Kong Monetary Authority (HKMA) mortgage rates; Census and Statistics Department (C&SD) household income; Land Registry sales counts; Home Affairs Department (HAD) district boundaries — with estate-level transaction history and a current snapshot of sale and rental listings crawled from agency website (https://www.squarefoot.com.hk/). The objective is to turn these comprehensive data into a **well-grounded decision tailored to the personal needs of the user**: a shortlist of estates to visit and a clear statement of what the budget can and cannot reach.

Empowered by this app, the user can see **whether** to buy or rent, **which** districts sit inside their budget, and **which** estates are worth a viewing.

## 2. The app at a glance

![Welcome page](app-report/stephen-buyer-01-home.png)

Three design ideas hold our app together:

**One shared brief.** The brief rail — household income, flat size, tenure path, deposit, mortgage rate, loan term, DSR cap or rent-to-income cap, and the selected district — is the where the users **customize their unique conditions and preferences**. If you change the items in the brief, the whole dashboards interact: the ceiling, the district ranking, the shortlist and the budget-buying chart all move together. 

**A clear decision path distinguishing between buy or rent.** Choosing **Buy** or **Rent** does not merely relabel the charts. Buyers get a mortgage ceiling, sale prices, yields, quartile history and a price-trend view; tenants get a rent cap, rent levels, rent movement, a rent-to-income trend and a district rent distribution. The same three stages are seen through two different analytical lenses.

**Overview, then filter, then detail.** Stage 1 is the territory-wide overview; stage 2 narrows to 18 districts and one selected district; stage 3 narrows to estates and individual listings. This funnel keeps the dashboards connected and makes the decisions coherent.

In our app, each stage asks one question, presents the evidence for it, and hands the user a smaller problem for the next stage.

- **Top bar** illustrates the user journey: Market → Districts → Shortlist.
- **Brief rail** is where the user input their financial standing and preferences: path (Buy/Rent), household income (exact input plus slider), flat size (200–800 ft²), the tenure-specific budget controls, a summary of the maximum price or rent, the district selector with a live shortlist count.
- **Stage header** points out the question to solve in the dashboard and a **Next** call to action that carries the decision process forward.
- **KPI strip (six cells)** are the numbers a user should read first: market indices and yield spread at stage 1; median, selected district, comparison, affordability count, listings and transactions at stage 2; matching estates, median price or rent, cheapest, best yield, median age and transactions at stage 3.
- **Main body** of the dashboards consists of visualizations that effectively convey the message behind the data and supports the users in making their decisions.

Every chart carries a **?** button that opens a data note explaining what the chart is, its sources and how it is processed. 


## 3. The decision workflow

This app is built as a **three-stage decision journey** for a user who intends to find a place to live in Hong Kong:

1. **Market pulse** — Do you want to be a buyer or a tenant?
2. **District explorer** — Where do you plan to live?
3. **Shortlist** — Which estates should you visit?

The workflow also allows for much flexibility. The user can, in the middle of the way, 

- **Change the path.** The rail's Buy/Rent control stays available. Switching re-renders stages 2 and 3 with the other tenure's metrics while keeping the selected district and the shortlist.
- **Change the district.** The stage-2 map, ranking, budget bars and rail selector are all inputs. Clicking the selected district again clears it, which is useful for comparing "all Hong Kong" with a specific area.
- **Change the constraint.** On stage 3, filters are additive constraints. Removing one widens the set immediately; the KPI strip and the table respond together.

The user eventually gets **a visit list and a budget map**: a small set of starred estates with detailed profile, plus a scatter that says what share of the current market is actually within reach.

**The brief rail** is where the user input their financial standing and preferences to turn our abstract question into arithmetic.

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

**Buyers** supply four numbers beyond income and flat size: a deposit percentage, a mortgage rate, a loan term and a DSR cap. The app converts them into a price ceiling:

- the **deposit** is the share of the price paid upfront; a 50% deposit means the loan is the other 50%;
- the **mortgage rate** is the annual interest rate on the loan;
- the **loan term** is the repayment period in years;
- the **DSR cap** (debt servicing ratio) is the maximum share of monthly household income that the mortgage payment may consume.

The app computes the largest loan whose monthly payment fits the DSR cap at that rate and term, then divides by the loan fraction to get the maximum price. It also computes the payment at that ceiling and the payment after a **+200 basis point** rate rise — a stress test two percentage points above the current rate.


**Tenants** supply a rent-to-income (RTI) cap instead. The maximum rent is simply income × cap. 

The rail summary is the user's affordability contract, from which we derive everything downstream: the district ranking, the budget-fit bars, the shortlist filter, the "what your budget buys" lines, etc. Changing a single input re-derives the whole journey, so our app feels more like a model rather than a set of static pages.


### 3.1 Stage 1 — Market pulse

![Market pulse](app-report/stephen-buyer-02-market.png)

**Purpose.** Stage 1 sets the context and forces the tenure decision. It asks: *Do you want to be a buyer or a tenant?* It answers with three decades of price and rent history, the relationship between rental yield and mortgage rates, the monthly cost of buying versus renting the same flat, and three plain-language signals.

**Filters.** The index window (5 years, 10 years, or all years from 1993); the RVD property class (All, or A–E); and the Buy/Rent choice in the decision panel or the rail. 

**The four panels.**

1. **Price and rent indices.** The RVD price and rental indices, rebased to 2019 = 100 so the two lines share a scale. Policy and rate events are marked on the timeline; the default 10-year window keeps the recent cycle legible. Reading it is a matter of slope and gap: which line is rising faster, where the lines cross, and what happened around the marked events. In this snapshot the price index is 88.8 (+11.0% year on year) and the rent index is 109.2 (+5.3%). Prices remain below their 2019 level, but they are rising faster than rents.
2. **Yield versus effective mortgage rate.** Gross rental yield is plotted against two mortgage benchmarks: the H-plan proxy (1-month HIBOR + 1.3 points) and the P-plan proxy (best lending rate − 2.5 points). The shaded band is the spread. When the yield line is below the mortgage line, the rent on a flat does not cover the interest on a typical loan — a negative-carry signal for an investor, and a useful reference for an owner comparing the cost of owning with the rent they would otherwise pay. Here the yield is 2.86% against a 3.97% effective rate, a spread of −1.11 points.
3. **Buy vs rent, same flat.** The 18-district median monthly rent and mortgage payment for a standard 500 ft² flat from 2001 to 2025, using a 70% loan over 30 years at each year's effective rate. The last crossover is 2025, when the two lines met; the chart shows how unusual the current relationship is in a longer historical context. **Depending on the financial stance users input to the brief, crossovers may move, affecting buy or rent choices.** The KPI strip gives the latest values: a median payment of `HK$21,269` against a median rent of `HK$21,456` — almost equal at the territory level.
4. **Rent or buy? Your call.** Three signals translate the charts into a decision: whether prices are rising faster than rents; whether borrowing costs more than the yield; and whether buying or renting costs more per month **for the user's flat size and mortgage terms**. The third signal is the personal one. 


### 3.2 Stage 2 — District explorer

![District explorer](app-report/stephen-buyer-03-explore.png)

**Purpose.** Stage 2 localises the decision. It asks: *Where do you plan to buy?* It compares all 18 districts on the metric the user chooses, under the ceiling or cap from the brief, and lets the user select a district for the next stage.

**Filters.** The map metric (Sale `$/ft²`, Price YoY, Yield for buyers; Rent `$/ft²`, Rent YoY, Yield for tenants); the quarter (2018-Q1 to 2026-Q4); the **In budget** toggle; and a comparison district.

**The panels.**

- **Choropleth map.** The selected metric for one quarter on the 18 District Council boundaries, land-only so the sea is excluded. Levels use quantile breaks, which spread the 18 districts across the colour ramp instead of letting one expensive outlier flatten the rest; year-on-year changes use a diverging scale centred on zero. Clicking a district selects it; clicking again clears it. The legend states the metric range and notes that grey means no data (with **In budget** on, districts outside the budget are greyed out as well).
- **Most-traded estates.** A box plot of the five estates with the most transactions in the selected district, one box per estate. The box spans the interquartile range (Q1–Q3) of each estate's quarterly average sale `$/ft²` history; the centre line is the median, the whiskers are the minimum and maximum, and the footer states how many of the five have enough history to draw. This is the stage's volatility and liquidity view: a long box means the estate's price has ranged widely; a short box means it has been stable.
- **Ranking.** All 18 districts as horizontal bars, sorted on the same metric and quarter as the map, coloured by region (blue Island, red Kowloon, green New Territories). The selected district is outlined; the comparison district is chosen in the header. Clicking a bar sets the comparison, and tooltips add the price or rent at the user's flat size and the income required at their settings.
- **Can I afford to buy/rent here?** All 18 districts sorted by the monthly price or rent of the user's flat size, against the ceiling or cap. Bars are green inside the limit, amber within 10% of it, and grey outside; buyers also see a dashed line for the +200 bp stressed ceiling. Clicking a bar selects the district. The footer states how many of the 18 are inside.
- **Gross yield (buyers only).** The selected district's gross yield against the 18-district median since 2018, with the median as a dashed reference. This is where a buyer can see whether an affordable district is also an income-producing one.
- **Trend / Price vs rent.** The selected district and comparison district against the Hong Kong median, with a toggle. In **Trend** mode, buyers see the selected metric over time — price `$/ft²`, price change or yield — while tenants see rent `$/ft²` plus rent-to-income bars on a right-hand axis, coloured green below the cap, amber from the cap to 100% of income, and red above. In **Price vs rent** mode, districts are plotted as sale `$/ft²` against rent `$/ft²`, with bubble size scaled by transaction volume and dashed lines for the user's ceiling and rent cap (the cap alone in rent mode).

### 3.3 Stage 3 — Shortlist

![Shortlist](app-report/stephen-buyer-04-shortlist.png)

**Purpose.** Stage 3 converts a district into a visit list and checks the budget against the actual market. It asks: *Which estates should you visit, and what does your budget buy?*

**Filters.** The header exposes age band (any, <10, 10–19, 20–39, 40+), MTR walk (any, ≤5, ≤10, >10), minimum number of transactions (≥1, ≥3, ≥5, ≥10), a budget-cap preset (auto, 4M/6M/8M/12M or none for buyers; 10k/15k/20k or none for tenants) and sort order (value, yield, age, volume). The district comes from the rail. Every filter is a constraint on the estate table; the scatter and the profile respond to the district and cap.

**The three panels.**

- **What your budget buys / What your rent buys.** A scatter of current listings in the selected district: saleable area on the x-axis against total asking price (buyers) or monthly rent (tenants) on the y-axis. Green points are within the budget, grey points above it; dashed lines mark the budget and the chosen flat size. The axes are clipped at the 99th percentile of area and total cost, and the subtitle states how many extreme listings were clipped. The footer reports the **reachable share** — the percentage of current listings whose total cost is inside the cap — and, for buyers, the **asking premium** versus transaction values. This is the market-context panel: it answers "what does the current asking market look like at your budget?" rather than "which estate is best?".
- **Shortlist table.** The matching estates, one row each: price or rent per ft², gross yield, building age, MTR walk, latest-quarter transactions, and a star. Clicking a row opens its profile; clicking the star adds it to the visit list. The table shows the top 15 rows and states when more estates match. Sorting is the user's lever: by value (cheapest per ft²), yield (income), age, or transaction volume (liquidity).
- **Estate profile.** Buyers see the estate's full-history sale `$/ft²` distribution: a quartile range from Q1 to Q3, a median line, min–max whiskers, a marker for the latest transaction, and the district median for reference. Tenants see the district's current rent distribution (p10–p90, with the p25–p75 band, median, the estate's own rent, and the user's cap), plus the cost at the chosen flat size. The users also see the location of estate on map so they can know more about the surroundings and plan for their visit. 


## 4. Two scenarios to simulate real cases

We illustrate how to use our app by considering two hypothetical user cases, a buyer and a tenant, whose financial standing and preferences very likely echo the users in reality. 

### 4.1 Stephen — buying on Hong Kong Island

**The household.** Stephen is 45, earns HK$150,000 a month, wants a 700 ft² flat, has a 50% deposit, expects a 3.88% mortgage over 25 years, and is willing to let the mortgage payment take 50% of income. He is comparing Central and Western with Southern.

**Step 0 — the brief.** Stephen opens the app, starts the journey, sets household income to HK$150,000 and flat size to 700 ft², then chooses **I'll buy** in the decision panel. The rail reveals the mortgage terms, which he sets: 50% deposit, 3.88%, 25 years and DSR 50%. The rail immediately reports a **HK$28.79M maximum price**, a **HK$75,000 monthly payment**, and a **HK$91,660 payment after a +200 bp stress**. Half the price is paid upfront, the loan is sized so that the payment is half his income, and the stress figure shows what happens if rates rise by two points.

![Stage 1 for Stephen](app-report/stephen-buyer-02-market.png)

**Step 1 — the market.** With the buy path set, Stephen reads the KPI strip: price index 88.8 (+11.0% year on year), rent index 109.2 (+5.3%), gross yield 2.86%, yield minus mortgage −1.11%, median payment HK$22,645 and median rent HK$30,038 at his 700 ft². The decision panel tells him three things: prices are rising faster than rents; borrowing costs more than the yield; and for **his** 700 ft² flat, buying costs HK$25,122 a month versus HK$31,850 to rent. That last signal is the one that matters to him: at his deposit and rate, owning is cheaper month to month than renting the same space at the territory median. The buy path is confirmed.

**Step 2 — the districts.** On stage 2 he keeps the map on Sale $/ft², leaves the quarter at 2026-Q4, and selects Central and Western. The KPI strip reports a Hong Kong median of HK$13,778/ft², his district at **HK$21,461/ft² (rank #2 of 18)**, Southern at HK$22,350/ft², **18 of 18 districts inside his ceiling**, 2,264 sale listings in the district and 247 transactions in the quarter.

![Stage 2 for Stephen](app-report/stephen-buyer-03-explore.png)

The map and ranking show the geography of price: the Island and southern Kowloon are dark, the New Territories light. The budget-fit panel is entirely green — his ceiling is so far above the market that affordability is not the binding constraint. The gross-yield panel shows Central and Western's yield against the 18-district median, and the price trend compares his district with Southern and the Hong Kong median. The conclusion is not "buy anywhere"; it is "the decision is now about yield, liquidity and preference, not affordability".

**Step 3 — the shortlist.** He moves to stage 3, sets **MTR ≤10** and sorts by **yield**. Twenty-five of the district's 88 estates match — a median age of 24 years and 153 transactions in the latest quarter across the set. The table is complete: every row has a price per ft², a yield, an age, a walk time and a transaction count. Smithfield Terrace leads at HK$16,133/ft² and 4.40%, with a 1-minute walk and 9 transactions; HongWay Garden is cheapest at HK$13,128/ft² and 4.30%, with 4 transactions. He stars both.

![Stage 3 for Stephen](app-report/stephen-buyer-04-shortlist.png)

The left panel gives the market context: **51% of 2,253 current sale listings are inside his ceiling**, and **34 extreme listings were clipped** at the 99th percentile so the cloud stays readable. The footer's **asking median +15.8% vs transactions** tells him that the current asking market is priced above recent transaction levels — useful when he makes an offer.

He opens HongWay Garden's profile.

![HongWay Garden profile](app-report/stephen-buyer-05-profile.png)

The profile places the estate on an OpenStreetMap locator centred on Sheung Wan, then says HK$13,128/ft², a 4.30% gross yield, 39 years old, a 3-minute walk, 412 units and 4 transactions in the latest quarter. Its full-history range runs from HK$2,612 to HK$18,442/ft², the latest marker is at HK$13,128, and the district median is HK$21,461. At 700 ft² the estate implies about **HK$9.19M**, comfortably inside his HK$28.79M ceiling. The profile is doing exactly what a viewing list needs: it places one estate against its own history and against the district, so Stephen can see that HongWay is cheap relative to the district — and that its four transactions mean less price evidence than Smithfield's nine.

**What Stephen leaves with.** A yield-sorted list of 25 walkable estates (the top 15 visible at once), two starred candidates, a budget verdict for each at 700 ft², and a market-level asking premium that frames his negotiation. His constraint was never "can I afford it"; the app let him spend his analysis on yield and liquidity instead.

### 4.2 The Fernandes family — renting in Sha Tin

**The household.** A family of four with HK$60,000 a month, looking for 600 ft², willing to spend up to 40% of income on rent. They are comparing Sha Tin with Tai Po and care about age, walkability and a market with enough transactions to trust.

**Step 0 — the brief.** They set household income to HK$60,000 and flat size to 600 ft², then choose **I'll rent** in the decision panel. The rail switches to the tenant variant; they set the RTI cap to 40% and the rail reports a **HK$24,000 maximum rent**. 

**Step 1 — the market.** The stage-1 KPIs are the same market facts, but the monthly-cost KPIs and the decision panel's signal now use 600 ft²: **HK$28,298 to buy versus HK$27,300 to rent**, and a median payment of HK$25,508 against a median rent of HK$25,747. Renting is marginally cheaper at their size, so the rent path is confirmed.

![Stage 1 for the Fernandes family](app-report/fernandes-renter-02-market.png)

**Step 2 — the districts.** Stage 2 switches to the tenant variant: the map metric is Rent $/ft², the ranking is rent, and the second row has a budget-fit panel and a rent trend instead of the buyer's yield panel. Sha Tin is selected; the KPI strip reports a Hong Kong median of HK$46/ft², **Sha Tin at HK$47/ft² (rank #9)**, Tai Po at HK$43/ft², **7 of 18 districts inside the HK$24,000 cap**, 130 rental listings in the district and 793 transactions.

![Stage 2 for the Fernandes family](app-report/fernandes-renter-03-explore.png)

The budget-fit panel shows the affordability frontier: seven districts are green, the rest grey. Sha Tin's median is above the cap. The rent trend is the tenant-specific panel: rent per ft² on the left axis and the rent-to-income ratio of their 600 ft² flat on the right, with bars coloured green below 40%, amber between 40% and 100%, and red above. At HK$47/ft², their ratio is about 47% — amber — and the history shows how often it has been inside the cap. The district view says Sha Tin is a stretch at the median.

**Step 3 — the shortlist.** On stage 3 they apply **Age 20–39**, **MTR ≤10**, **Txn ≥5** and sort by **value**. Nine of the district's 125 estates survive, at **HK$31–40/ft²** — Villa Oceania (HK$31), Villa Athena (HK$33), Pristine Villa (HK$36), and a cluster at HK$37–38 including Vista Paradiso, The Waterside, Marbella, Royal Ascot and Monte Vista. The table's median is HK$37/ft². They star Villa Oceania and Villa Athena.

The right-hand panel is the check on the district view: **5% of 130 current rental listings are inside their cap**, and 3 extreme listings were clipped. The market is mostly above their budget — but the estate-level filter has found the exceptions. The KPI strip summarises the filtered set: median HK$37/ft², cheapest HK$31/ft² (Villa Oceania), best yield 4.00% (Monte Vista), median age 28 and 78 matching transactions. The district rent distribution on Villa Athena's profile runs from HK$33 to HK$59/ft² at the 10th–90th percentiles; the estate's own HK$33 sits at the 10th percentile, well below the district median.

![Stage 3 for the Fernandes family](app-report/fernandes-renter-04-shortlist.png)

They star Villa Athena and open its profile.

![Villa Athena profile](app-report/fernandes-renter-05-profile.png)

Villa Athena is HK$33/ft², a 3.50% gross yield, 32 years old, a 7-minute walk, 1,064 units and 6 transactions. At 600 ft² the implied rent is **HK$19,800**, inside their HK$24,000 cap — a rent-to-income ratio of 33%, with about HK$4,200 of headroom.

**What the family leaves with.** Nine affordable estates, a clear cheapest option in Villa Oceania and a second-place Villa Athena with more headroom, a profile that places the chosen estate below the district median, and a budget verdict at their exact flat size. The district median said "Sha Tin is a stretch"; the estate list said "these nine are not". That is the drill-down doing real work.

### 4.3 What the two walkthroughs show

| | Stephen (buy) | Fernandes family (rent) |
|---|---|---|
| Brief | HK$150k, 700 ft², 50% deposit, 3.88%, 25 yrs, DSR 50% | HK$60k, 600 ft², RTI 40% |
| Affordability  (derived from brief) | HK$28.79M ceiling; HK$75,000 payment; HK$91,660 stressed | HK$24,000 rent cap |
| Stage 1 | Buying cheaper: HK$25,122 vs HK$31,850 per month | Renting cheaper: HK$27,300 vs HK$28,298 per month |
| Stage 2 | Central and Western at HK$21,461/ft² (rank #2); 18/18 affordable; 2,264 sale listings | Sha Tin at HK$47/ft² (rank #9); 7/18 affordable; 130 rental listings |
| Stage 3 | 25 estates after MTR ≤10, sorted by yield | 9 estates after age/MTR/transaction filters, sorted by value |
| Market context | 51% of 2,253 listings in budget; asking +15.8% vs transactions | 5% of 130 listings in budget |
| Shortlisting | HongWay Garden: HK$13,128/ft², 4.30%, HK$9.19M at 700 ft² | Villa Athena: HK$33/ft², 3.50%, HK$19,800 at 600 ft² |
| Binding constraint | Preference, yield and liquidity | Rent cap and unit size |

Our app does not produce a single "correct" answer; it produces a shortlist of choices for a specific household. We can provide practical solutions to the user, whether he / she is a buyer who is choosing between yields, or a renter who is choosing between nine estates that fit under a cap.

## 5. Why our visualisations work

The app succeeds because each visualisation is tied to a question, an encoding and an action.

Several properties make our visualizations effective and informative.

**Coordinated multiple views.** The brief rail is shared; the district selection propagates to the map, ranking, budget fit, yield and trend; the comparison district is consistent across panels; the shortlist filters propagate to the table and the KPI strip. **The user does not have to reconcile panels that used different quarters, metrics or district selections.**

**Appropriate encodings.** Time series use position and slope; rankings use length; the map uses colour for level and a diverging scale for change; the box plot uses position and spread; the scatter uses position and colour; the profile uses position on a distribution. The encodings match the comparison the user is being asked to make.

| Question | Visual | Encoding | What to look for | Decision it supports |
|---|---|---|---|---|
| Is the cycle turning? | Price and rent indices | Two lines on a shared 2019 = 100 scale, with event markers | Slope, gap between lines, crossings, behaviour around events | Timing and tenure |
| Does rent cover the mortgage? | Yield vs effective mortgage | Yield line against two rate lines, plus a shaded spread | Sign and size of the spread | Investor cash flow; owner comparison |
| Is buying cheaper than renting this month? | Buy vs rent, same flat | Two lines, crossover marker | Which line is higher; where they cross | Tenure choice |
| Which districts can I afford? | Budget-fit bars | Length/position against the ceiling or cap; green/amber/grey | Bar position relative to the dashed limit | Shortlist of districts |
| Where are prices or rents high? | Ranking | Length, sorted order, region colour | Order and relative bar length | Trade-off between location and cost |
| Which estate is volatile? | Most-traded estates box plot | Box (Q1–Q3), median, whiskers | Box length and whisker span | Risk and timing |
| Which estates fit my brief? | Shortlist table | Columns, sort, filters | Price/rent per ft², yield, age, MTR, transactions | Visit list |
| Is the asking price fair? | Scatter footer and estate profile | Position within a distribution; premium versus transactions | Percentile, premium, distance from district median | Offer range |
| What does my budget buy? | Listings scatter | Area vs total cost, budget and size lines, colour | Density inside the budget line; reachable share | Expectations and negotiation |

**Direct manipulation.** Clicking a district, a bar or a map polygon selects it; clicking the selected district clears it; the In-budget toggle applies the budget lens; the star turns a row into a task; the data-note button explains the method. The interface rewards exploration because every view is also an input.

**Progressive disclosure.** The KPI strip gives the headline; the panels give the evidence; the profile gives the detail; the data notes give the method, allowing the user to gradually grasp the whole picture in a natural and effortless way.

**Hypothesis support.** The panels are arranged so that a question can be turned into a test:

- *"If the yield is below the mortgage rate, renting may be cheaper than owning for cash flow."* Check the yield spread and the monthly-cost signal.
- *"If the district median is above my cap but some estates are below it, the district is a screen, not a verdict."* Check the budget-fit bar, then the estate table. The Fernandes family is the worked example.
- *"If an estate's latest price is near the top of its own history, the negotiating range is thin; if it is near the bottom, there may be room."* Check the quartile range and the latest marker. HongWay's latest sits below its historical maximum and far below the district median.
- *"If the asking premium is large, transactions are the better reference for an offer."* Check the scatter footer. Stephen's +15.8% is the prompt.
- *"If the box plot is wide, the estate's price is volatile; if transaction counts are thin, the price evidence is weak."* Check the stage-2 box plot and the stage-3 transaction column.

Our app puts the evidence for each question and guides the users through the decision process.


## 6. Limitations and further work

- The crawl is a snapshot of Squarefoot as of Sept 2026, so we don't have historical rental listings, and data for some districts are sparse.
- Listing prices are asking prices and may not reflect transaction prices.

In the future, we can cooperate with real estate agencies to provide complete data, enabling more coverage on historic trends, transaction prices, and estate data. 

## 7. Conclusion

Our Hong Kong private housing guide uses data visualization to answer the core questions that the users face: **should I rent or buy, in which district, and which estates should I actually visit?**. It creates a user journey that starts with the market cycle and buy/rent choice, proceeds with a district explorer filtered by affordability, and ends with a shortlist of estates to visit and a glance of what the budget buys. Throughout the decision workflow, the user has the flexibility to adjust financial information and preferences in the brief rail, and the whole dashboards interact: the ceiling, the district ranking, the shortlist and the budget-buying chart all move together. 

In this report, we also showcase how to use our app by considering two hypothetical user cases, a buyer and a tenant, whose financial standing and preferences very likely echo the users in reality. 

Looking further, we can cooperate with real estate agencies to publish this app in production settings.\
\
\
\
\
\
\
\
\
COMP7507 Group 24

## 8. Appendix: sources and terminologies

**Data sources.**

| Source | Role |
|---|---|
| [Rating and Valuation Department](https://www.rvd.gov.hk/en/publications/property_market_statistics.html) | Price, rent and yield indices; sale counts; completions |
| [Hong Kong Monetary Authority](https://www.hkma.gov.hk/eng/data-publications-and-research/data-and-statistics/monthly-statistical-bulletin/) | Mortgage survey, HIBOR and best lending rate |
| [Census and Statistics Department](https://www.censtatd.gov.hk/en/web_table.html?id=130-06806) | Median household income and household size by district |
| [Land Registry](https://data.gov.hk/en-data/dataset/hk-lr-data4-landreg) | Monthly sale counts and consideration |
| [Home Affairs Department](https://data.gov.hk/en-data/dataset/hk-had-json1-hong-kong-administrative-boundaries) | 18 district boundaries, clipped to land |
| [Squarefoot](https://www.squarefoot.com.hk/) | Current listings and estate-level quarterly price series |

**Terminologies**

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