import seaborn as sns
import matplotlib.pyplot as plt

# -------------------------------------------------
# Step 1: Load the built-in Titanic dataset
# -------------------------------------------------

titanic = sns.load_dataset("titanic")

# Display first few records
print(titanic.head())

# -------------------------------------------------
# Step 2: Create grouped count plot
# x-axis  -> Passenger class
# hue     -> Gender
# -------------------------------------------------

sns.countplot(
    x="pclass",
    hue="sex",
    data=titanic
)

# -------------------------------------------------
# Step 3: Customize the chart
# -------------------------------------------------

plt.title("Gender-wise Passenger Distribution Across Travel Classes")
plt.xlabel("Travel Class")
plt.ylabel("Number of Passengers")

# Change x-axis labels
plt.xticks(
    [0, 1, 2],
    ["First Class", "Second Class", "Third Class"]
)

# Display legend
plt.legend(title="Gender")

# Improve layout
plt.tight_layout()

# -------------------------------------------------
# Step 4: Display the plot
# -------------------------------------------------

plt.show()