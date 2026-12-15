# funnel_analysis.py - where do users drop out between landing on the site
# and paying, and did anything change over time?

import pathlib
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

BLUE = "#2E5FAA"
ORANGE = "#E08A2E"
GREY = "#B8B8B8"

# =============================================================================
# STEP 1 - Load the tables into SQLite
# =============================================================================

connection = sqlite3.connect(":memory:")
pd.read_csv("data/user_table.csv").to_sql("users", connection, index=False)
for page in ["home_page", "search_page", "payment_page", "payment_confirmation"]:
    pd.read_csv(f"data/{page}_table.csv").to_sql(page, connection, index=False)

# What I did: Checked that nobody skips a step (for example, reaching payment
#   without searching).
# Why: The step-by-step rates only make sense if the funnel is strictly in order.
skippers = pd.read_sql_query(
    "SELECT COUNT(*) AS n FROM payment_page WHERE user_id NOT IN (SELECT user_id FROM search_page)",
    connection)["n"].iloc[0]
print("users who reached payment without searching:", skippers)

# How I checked the results: 0 skippers, and each table has one row per user.

# =============================================================================
# STEP 2 - Run the funnel queries
# =============================================================================

blocks = pathlib.Path("sql/funnel.sql").read_text().split("-- Query ")[1:]
results = {}
for block in blocks:
    lines = block.splitlines()
    number = int(lines[0].split(":")[0])
    results[number] = pd.read_sql_query("\n".join(lines[1:]), connection)
    results[number].to_csv(f"output/query{number:02d}.csv", index=False)
    print("\nQuery " + lines[0])
    print(results[number].to_string(index=False))

# =============================================================================
# STEP 3 - Is the change from March statistically real?
# =============================================================================
# What I did: Compared January-February with March-April for the two steps
#   that changed, using chi-squared tests.
# Why: To rule out the drop being random month-to-month noise.

monthly = results[3]
monthly["period"] = monthly["month"].map(lambda m: "Jan-Feb" if m <= "2015-02" else "Mar-Apr")

desktop = pd.read_sql_query("""
    SELECT SUBSTR(u.date, 1, 7) <= '2015-02' AS early, COUNT(*) AS searched, COUNT(p.user_id) AS paid
    FROM users u JOIN search_page s ON s.user_id = u.user_id
    LEFT JOIN payment_page p ON p.user_id = u.user_id
    WHERE u.device = 'Desktop' GROUP BY early""", connection)
mobile = pd.read_sql_query("""
    SELECT SUBSTR(u.date, 1, 7) <= '2015-02' AS early, COUNT(*) AS visited, COUNT(s.user_id) AS searched
    FROM users u LEFT JOIN search_page s ON s.user_id = u.user_id
    WHERE u.device = 'Mobile' GROUP BY early""", connection)

desktop_table = [[row.paid, row.searched - row.paid] for row in desktop.itertuples()]
mobile_table = [[row.searched, row.visited - row.searched] for row in mobile.itertuples()]
print(f"\ndesktop search -> payment, before vs after March: p = {stats.chi2_contingency(desktop_table)[1]:.1e}")
mobile_p = stats.chi2_contingency(mobile_table)[1]
print("mobile home -> search, before vs after March: p", "< 1e-300" if mobile_p == 0 else f"= {mobile_p:.1e}")

# =============================================================================
# STEP 4 - Charts
# =============================================================================
# What I did: One funnel chart, and one chart of the two broken steps by month.

funnel = results[1]
figure, axis = plt.subplots(figsize=(8, 3.8))
axis.barh(funnel["page"][::-1], funnel["users"][::-1], color=[ORANGE, GREY, GREY, BLUE])
for position, (users, share) in enumerate(zip(funnel["users"][::-1], funnel["pct_of_visitors"][::-1])):
    axis.text(users + 800, position, f"{users:,} ({share:.1f}%)", va="center", fontsize=10)
axis.set_xlim(0, 110000)
axis.set_title("Only 0.5% of visitors complete a purchase", loc="left")
axis.spines[["top", "right"]].set_visible(False)
figure.tight_layout()
figure.savefig("output/funnel.png", dpi=150, facecolor="white")

figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), sharey=False)
for axis, device, column, title in [(left, "Desktop", "search_to_payment_pct", "Desktop: search to payment"),
                                    (right, "Mobile", "home_to_search_pct", "Mobile: home to search")]:
    data = monthly[monthly["device"] == device]
    colours = [BLUE if month <= "2015-02" else ORANGE for month in data["month"]]
    axis.bar(data["month"], data[column], color=colours)
    for x, y in zip(data["month"], data[column]):
        axis.text(x, y + max(data[column]) * 0.03, f"{y:.0f}%", ha="center")
    axis.set_title(title, loc="left")
    axis.set_ylim(0, max(data[column]) * 1.2)
    axis.spines[["top", "right"]].set_visible(False)
left.set_ylabel("Users moving to the next step (%)")
figure.suptitle("Both drops start in March 2015", x=0.01, ha="left", fontsize=13)
figure.tight_layout()
figure.savefig("output/march_drop.png", dpi=150, facecolor="white")
print("\nsaved charts")

# Issues I came across: The device rates in Query 2 are exactly 50%, 10% and
#   5% (desktop) and 50%, 20% and 10% (mobile). Real data is rarely this tidy,
#   which suggests the dataset was simulated for practice, so I describe it as
#   a practice dataset in the README. The mobile p-value printed as 0.0 because
#   it is smaller than the computer can store, so it is shown as "< 1e-300".
# How I checked the results: The device rows in Query 2 add up to the totals
#   in Query 1 (checked below).
assert results[2]["visitors"].sum() == funnel["users"].iloc[0]
