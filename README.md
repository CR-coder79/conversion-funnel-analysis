# Website Conversion Funnel Analysis

Where do visitors drop out between landing on an e-commerce site and paying? This project follows 90,400 users through four steps (Home, Search, Payment, Confirmation) from January to April 2015, using SQL.

![Funnel](output/funnel.png)

**Skills:** funnel metrics in SQL (`LAG`, `FIRST_VALUE`, `LEFT JOIN`s, conditional counts), segmenting by device and time, chi-squared tests, and turning a data pattern into a recommendation.

## How to run

```
pip install -r requirements.txt
python download_data.py
python funnel_analysis.py
```

The SQL is in [`sql/funnel.sql`](sql/funnel.sql).

## What I found

**1. Most users are lost between search and payment.** Half of visitors search (45,200), but only 6,030 reach payment, the biggest loss in absolute numbers (39,170 users). Overall, only 452 visitors (0.5%) buy.

**2. Mobile users convert four times better.** 1.0% of mobile visitors buy, against 0.25% on desktop. Mobile is better at every step after search.

**3. Something broke in March 2015, on both devices.**

![March drop](output/march_drop.png)

- **Desktop:** the share of searchers moving to payment fell from 16% to 4%.
- **Mobile:** the share of visitors who searched fell from 80% to 20%.
- Both changes happened in the same month and are far too large to be chance (chi-squared p < 0.001). Purchases fell from 362 in January and February to 90 in March and April.

Sex makes little difference (0.53% of women and 0.47% of men buy).

## Recommendations

1. **Investigate the March changes first.** Sudden drops on two different pages in the same month point to a site change, such as a new release, a bug, or a tracking problem, rather than customers changing their minds. Check what was released in early March.
2. **Fix the mobile home page.** Before March, 80% of mobile visitors went on to search. Getting back to that level would roughly multiply mobile sales by four.
3. **Learn from mobile on desktop.** Mobile users who reach payment complete twice as often (10% vs 5%), so test bringing the mobile checkout design to desktop.

## Notes

The rates in this dataset are unusually round (for example exactly 50%, 10% and 5% on desktop), so it appears to be a simulated practice dataset. The methods are the same ones you'd use on real website data. Data: a well-known funnel analysis exercise, via a [public GitHub copy](https://github.com/StephenPierzchajlo/Funnel-Analysis-And-Conversion-Rate).
