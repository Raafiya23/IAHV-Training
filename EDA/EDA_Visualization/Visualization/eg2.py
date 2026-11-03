import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------------------------
# Step 1: Create the dictionary
# -------------------------------------------------

profit_data = {
    "Development": [200, 195, 250],
    "ILP": [400, 418, 431],
    "CT": [195, 150, 188],
    "ITIS": [200, 230, 270],
    "Others": [150, 155, 17]
}

# -------------------------------------------------
# Step 2: Create DataFrame
# Years are used as the index
# -------------------------------------------------

df = pd.DataFrame(
    profit_data,
    index=[2017, 2018, 2019]
)

print("Profit Data:")
print(df)

# -------------------------------------------------
# Step 3: Create grouped bar chart
# -------------------------------------------------

ax = df.plot(
    kind="bar",
    figsize=(10, 6)
)

# -------------------------------------------------
# Step 4: Customize the chart
# -------------------------------------------------

plt.title("Department-wise Profit Percentage (2017-2019)")
plt.xlabel("Year")
plt.ylabel("Profit Percentage")

plt.legend(
    title="Department",
    loc="upper left"
)

# Background color
plt.gca().set_facecolor("xkcd:silver")

# Add grid
plt.grid(
    axis="y",
    linestyle="--",
    alpha=0.5
)

# Adjust layout
plt.tight_layout()

# -------------------------------------------------
# Step 5: Display the chart
# -------------------------------------------------

plt.show()