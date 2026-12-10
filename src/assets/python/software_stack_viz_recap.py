import pandas as pd
import plotly.express as px
import numpy as np
import json

# 1. LOAD THE DATA
try:
    with open("assets/json/20261210-repos_data_for_plot.json", "r") as f:
        repos_data = json.load(f)
    repos_data = pd.DataFrame(repos_data).to_dict(orient="records")

except FileNotFoundError:
    print("Note: Dashboard file not found.")
    raise


MISSION_LABELS = {0: "all", 1: "Core", 2: "Deep", 3: "BGC", 4: "Polar"}

DATA_LABELS = {
    1: "Transmitted data",
    2: "Decoded data, available on (G)DAC",
    3: "Real-time data (R, A mode)",
    4: "Delayed-mode data (D mode)",
}


def data_labels(data_level: int | float) -> str:
    level = int(np.rint(data_level / 10))
    # return DATA_LABELS.get(level, '?')
    return f"Input data level: [L{level}] {DATA_LABELS.get(level, '?')}"


# 1. Convert the list of dictionaries into a DataFrame
df = pd.DataFrame(repos_data)
# df['mission_id_fuzz_shifted'] = df['mission_id_fuzz'] + 10
df["data_label"] = df["data_level_fuzz"].apply(data_labels)
df["mission_label"] = df["mission_id_fuzz"].apply(
    lambda x: MISSION_LABELS.get(int(np.rint(x / 10)), "?")
)
df["url"] = "https://github.com/euroargodev/" + df["name"]


# 2. Generate the plot
fig = px.scatter(
    df,
    x="mission_id_fuzz",  # X-axis: Commit Date
    y="data_level_fuzz",  # Y-axis: Data Level (accessed by string due to hyphen)
    color="health",  # Color mapped by Health Score
    custom_data=[
        "name",
        "data_label",
        "mission_label",
        "sil",
        "url",
    ],  # replaces hover_data
    # symbol='sil',               # Optional: Size points by SIL level for better visibility
    labels={
        "health": "Health Score (%)",
        "name": "Repo",
        "data_level_fuzz": "Input Data Level",
        "mission_id_fuzz": "Mission",
    },
    color_continuous_scale="RdYlGn",  # Red (Low) -> Yellow -> Green (High)
    range_color=[0, 100],
)

# 4. Apply styling

fig.update_xaxes(tickfont=dict(family="Courier New, monospace", size=16, weight="bold"))
fig.update_yaxes(tickfont=dict(family="Courier New, monospace", size=16, weight="bold"))
fig.update_traces(
    marker=dict(size=22, line=dict(width=1, color="LightGray")),  # DarkSlateGrey
    selector=dict(mode="markers"),
)
fig.update_traces(
    marker=dict(size=22, line=dict(width=1, color="LightGray")),
    hovertemplate=(
        "<b>Software: %{customdata[0]}</b><br>"
        "Argo mission: %{customdata[2]}<br>"
        # "Input data level: %{customdata[1]}<br>"
        "%{customdata[1]}<br>"
        # "SIL: %{customdata[3]}<br>"
        "Compliance score: %{marker.color:.0f}%<br>"
        "<i>Click to open repo↗</i>"
        "<extra></extra>"
    ),
)
fig.update_layout(
    xaxis=dict(
        tickmode="array",
        tickvals=[0, 10, 20, 30, 40],
        ticktext=["all", "Core", "Deep", "BGC", "Polar"],
    ),
    yaxis=dict(
        tickmode="array", tickvals=[10, 20, 30, 40], ticktext=["L1", "L2", "L3", "L4"]
    ),
)
fig.update_layout(coloraxis_showscale=False)

fig.update_layout(
    title_font=dict(family="Courier New, monospace", size=16, weight="bold"),
    font=dict(family="Courier New, monospace", size=16),
    height=500,
    # width=900,
    template="plotly_white",
)

# 5. Render the figure for Quarto

js = """
var plot = document.getElementById('{plot_id}');
plot.on('plotly_click', function(data) {
    var url = data.points[0].customdata[4];
    if (url) { window.open(url, '_blank'); }
});
"""

fig.show(post_script=js)
