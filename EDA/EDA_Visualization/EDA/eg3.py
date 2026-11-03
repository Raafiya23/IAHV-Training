import pandas as pd

#Get the number of players
n = int(input("Enter the number of players: "))

if n < 12 or n > 16:
    print("Team must contain 12 to 16 members")
else:
    players = []
    for i in range(n):
        name = input(f"Enter player {i+1} name: ")
        players.append(name)

    player_series = pd.Series(players)

    print(player_series)