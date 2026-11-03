import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

df = pd.read_csv("student_scores.csv")

# Plotting the three subject score distributions side-by-side
plt.figure(figsize=(8, 5))
sns.boxplot(data=df[["Math", "Science", "English"]])
plt.title("Subject Score Distribution")
plt.ylabel("Scores")
plt.xlabel("Subjects")
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.show()