import seaborn as sns
import matplotlib.pyplot as plt

#Load the built-in Titanic dataset
titanic = sns.load_dataset("titanic")

#Display first 5 records
print(titanic.head(5))

#Remove rows where age or fare is missing
data = titanic.dropna(subset=["age", "fare", "pclass"])

#Create a scatter plot
plt.scatter(
    data["age"],
    data["fare"],
    c=data["pclass"],
    cmap="viridis"
)

#Add title and labels
plt.title("Titanic Passenger Age vs Fare")
plt.xlabel("Age")
plt.ylabel("Fare")

# Add color bar to show passenger class
plt.colorbar(label="Passenger Class")

# Display the plot
plt.show()