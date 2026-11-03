import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# -------------------------------------------------
# Step 1: Load the dataset
# -------------------------------------------------

file_path = "marks.csv"

df = pd.read_csv(file_path, sep=',')

# Display first few records
print(df.head())

# -------------------------------------------------
# Step 2: Create the boxplot
# -------------------------------------------------

sns.boxplot(
    x="sub1",
    y="sub2",
    data=df
)

# -------------------------------------------------
# Step 3: Add title and labels
# -------------------------------------------------

plt.title("Age Distribution by Education Level")
plt.xlabel("Education Level")
plt.ylabel("Age")

# -------------------------------------------------
# Step 4: Display the plot
# -------------------------------------------------

plt.show()