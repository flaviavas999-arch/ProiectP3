import roads
import os
import osmnx as ox
from matplotlib import pyplot as plt
Path_Strazi = "Modul_2/Date_Intrare/Strazi.gpkg"
def Validare_Date():
    
    if not os.path.exists(Path_Strazi):
        print("Files missing, downloading...")
        roads.import_streets(Path_Strazi)
    else:
        print("Files already exist, skipping download.")

Validare_Date()
    #crs->epsg=32634
roads.Preprocess_Strazi(Path_Strazi)
Strazi = roads.load_streets(Path_Strazi)

fig, ax = ox.plot_graph(Strazi,figsize=(10, 10), node_size=1,node_color='blue', edge_color='green', edge_linewidth=1, bgcolor='grey', show=False, close=False)
ax.set_title("Roads in Timisoara, Romania", fontsize=15)
ax.legend(["Strazi", "Intersectii"], loc="upper right", fontsize=10)
plt.show()
