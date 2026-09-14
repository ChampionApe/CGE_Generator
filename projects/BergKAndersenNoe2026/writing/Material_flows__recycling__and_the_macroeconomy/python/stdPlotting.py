"""Similar to GitHub.com/ChampionApe/CGE_Generator/blob/main/stdPlotting.ipynb"""

########################################################################################
#   Default plotting settings
########################################################################################
import matplotlib as mpl
import matplotlib.pyplot as plt

# %matplotlib inline
plt.style.use("seaborn-v0_8-whitegrid")
mpl.style.use("seaborn-v0_8")
plt.rcParams["figure.figsize"] = (10, 6.2)  #  golden ratio
# plt.rcParams['font.family'] = 'Palatino Linotype'
plt.rcParams["font.family"] = "DejaVu Serif"
plt.rcParams["legend.loc"] = "upper center"
plt.rcParams["legend.frameon"] = True
plt.rcParams["mathtext.fontset"] = "cm"
prop_cycle = plt.rcParams["axes.prop_cycle"]
colors = prop_cycle.by_key()["color"]
long_colors = [
    "#1f78b4",
    "#33a02c",
    "#b2df8a",
    "#a6cee3",
    "#fb9a99",
    "#e31a1c",
    "#fdbf6f",
    "#ff7f00",
    "#cab2d6",
    "#6a3d9a",
    "#ffff99",
    "#b15928",
]


########################################################################################
#   Predetermined font sizes:
########################################################################################
def largeFont():
    SMALL_SIZE = 24
    MEDIUM_SIZE = 28
    BIGGER_SIZE = 32
    plt.rcParams["font.size"] = SMALL_SIZE  #  default font size
    plt.rcParams["axes.titlesize"] = BIGGER_SIZE  #  font size of the axes title
    plt.rcParams["axes.labelsize"] = MEDIUM_SIZE  #  font size of the x and y labels
    plt.rcParams["xtick.labelsize"] = SMALL_SIZE  #  font size of the x-axis tick labels
    plt.rcParams["ytick.labelsize"] = SMALL_SIZE  #  font size of the y-axis tick labels
    plt.rcParams["legend.fontsize"] = SMALL_SIZE  #  font size of the legend
    plt.rcParams["figure.titlesize"] = BIGGER_SIZE  #  font size of the figure title
