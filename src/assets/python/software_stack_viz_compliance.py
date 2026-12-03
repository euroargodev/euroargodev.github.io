import json
import plotly.graph_objects as go

# 1. LOAD THE DATA
try:
    # Source: https://euroargodev.github.io/Software-Evaluator/dashboard/
    with open('assets/json/20261125-dashboard_data.json', 'r') as f:
        dashboard_data = json.load(f)

    # Source: https://github.com/orgs/euroargodev/projects/24/views/9?sliceBy%5Bvalue%5D=Software+and+libraries
    with open('assets/json/20261201-euroargodev-software-repo-census.json', 'r') as f:
        soft_repo_census = json.load(f)

except FileNotFoundError:
    print("Note: Dashboard file not found.")
    raise

# 2. PROCESS THE DATA (Calculating SIL/Health)
repos_data = []
for entry in dashboard_data:
    repo_name = entry["repository"]["repo"]
    if len([r for r in soft_repo_census if r['content']['title'] == repo_name]) == 1:
        sil = entry["repository"].get("sil_level", 1)

        # Calculate Health Score (Percentage of met guidelines, those auto evaluated)
        total_weight = entry['stats']['autoCriteria']
        met_weight = entry['stats']['metCriteria']

        health_score = (met_weight / total_weight * 100) if total_weight > 0 else 0

        repos_data.append({
            "name": repo_name,
            "sil": sil,
            "health": health_score,
            "status": "Critical" if health_score < 50 else ("Warning" if health_score < 80 else "Healthy")
        })

# Sort by SIL level (bottom to top in chart: 1 -> 9)
# repos_data.sort(key=lambda x: x["sil"])

# Sort by SIL level (Descending: Highest SIL at top of pyramid)
repos_data.sort(key=lambda x: x["sil"], reverse=True)


# 3. CREATE THE VISUALIZATION LIGHT MODE
fig = go.Figure()

colors_map = {
    "Critical": "#ef5350", # Red
    "Warning":  "#feca57", # Orange
    "Healthy":  "#43a047"  # Green
}

# Prepare trace data
x_scores = [d['health'] for d in repos_data]
# y_labels = [f"SIL {d['sil']} - {d['name']}" for d in repos_data]
# y_labels = [f"{d['name']} [SIL {d['sil']}]" for d in repos_data]
y_labels = [f"{d['name']}" for d in repos_data]
colors = [colors_map[d['status']] for d in repos_data]

# Add the main bar trace
fig = fig.add_trace(go.Bar(
    x=x_scores,
    y=y_labels,
    orientation='h',
    name='Health Score',
    marker=dict(
        color=colors,
        line=dict(color='white', width=2)  # White gaps between stack blocks
    ),
    text=[f"{score:.0f}%" for score in x_scores],
    textposition='auto', # Now valid because we are using a Bar chart!
    hoverinfo='y+x',
))

# Update layout to look like a "Stack" or Pyramid base
fig_light = fig.update_layout(
    # title_text="<b>ARGO SOFTWARE AND LIBRARIES HEALTH (Pyramid View)</b>",
    # yaxis_title="Repository & Integration Level",
    xaxis_title="Auto-Compliance Score (%)",
    font=dict(family="Courier New, monospace", size=12),
    height=800,
    showlegend=False, # Hide legend as labels are on the chart
    template='plotly_white',
    yaxis=dict(autorange="reversed"), # Ensure SIL 9 is at the top
    xaxis=dict(range=[0, max(105, max(x_scores) + 5)]) # Dynamic range based on data
)

# Render the figure for Quarto
fig_light.show()