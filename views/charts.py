"""charts.py - the charts of all pages (Plotly)."""

import plotly.graph_objects as go
import streamlit as st

POSITIVE, NEGATIVE, GREY = "#257de0", "#ec4647", "#c3c9d2"      # blue and red are safe for colour blindness
PHONE_COLOURS = ("#6a4ce2", "#f47230")                          # Phone A, Phone B


def show(figure, height, key):
    figure.update_layout(height=height, margin={"l": 8, "r": 8, "t": 30, "b": 8}, plot_bgcolor="white",
                         paper_bgcolor="white", font={"family": "Source Sans, sans-serif", "size": 14, "color": "#16202e"},
                         legend={"orientation": "h", "y": 1.0, "yanchor": "bottom", "x": 0, "traceorder": "normal"})
    figure.update_xaxes(automargin=True)
    figure.update_yaxes(automargin=True, ticksuffix="  ")
    st.plotly_chart(figure, width="stretch", theme=None, key=key, config={"displayModeBar": False})


def opinion_bars(features, positive):
    """One bar per feature: share of positive and negative opinions. positive = list of percentages."""
    figure = go.Figure()
    for name, shares, colour in (("Positive", positive, POSITIVE), ("Negative", [100 - p for p in positive], NEGATIVE)):
        figure.add_bar(y=features, x=shares, name=name, orientation="h", width=0.55,
                       marker={"color": colour, "line": {"color": "white", "width": 2}, "cornerradius": 4},
                       text=[f"{share}%" for share in shares], textposition="inside", insidetextanchor="middle",
                       textfont={"color": "white"}, hovertemplate="%{y}: %{x}% " + name.lower() + "<extra></extra>")
    figure.update_layout(barmode="stack", xaxis={"visible": False, "range": [0, 100]}, yaxis={"autorange": "reversed"})
    return figure


def count_bars(features, counts):
    """One bar per feature: how many reviews talk about it."""
    figure = go.Figure(go.Bar(y=features, x=counts, orientation="h", width=0.55, text=[f"{n:,}" for n in counts],
                              textposition="outside", cliponaxis=False, marker={"color": "#2370cd", "cornerradius": 4},
                              hovertemplate="%{y}: %{x:,} reviews<extra></extra>"))
    figure.update_layout(xaxis={"visible": False, "range": [0, max(counts) * 1.15]}, yaxis={"autorange": "reversed"})
    return figure


def phone_dots(rows, name_a, name_b):
    """One line per feature with a dot for each phone. Far apart = a big difference."""
    rows = [row for row in rows if row["A opinions"] and row["B opinions"]]
    features = [row["Feature"] for row in rows]
    figure = go.Figure()
    for row in rows:
        figure.add_scatter(x=[row["A positive %"], row["B positive %"]], y=[row["Feature"]] * 2, mode="lines",
                           line={"color": GREY, "width": 3}, showlegend=False, hoverinfo="skip")
    for side, other, name, colour in (("A", "B", name_a, PHONE_COLOURS[0]), ("B", "A", name_b, PHONE_COLOURS[1])):
        # The number is written on the outer side of the pair, so the two numbers never overlap.
        outside = ["middle right" if (row[f"{side} positive %"], side) > (row[f"{other} positive %"], other)
                   else "middle left" for row in rows]
        figure.add_scatter(x=[row[f"{side} positive %"] for row in rows], y=features, mode="markers+text", name=name,
                           marker={"size": 16, "color": colour, "line": {"color": "white", "width": 2}},
                           text=[f"  {row[f'{side} positive %']}%  " for row in rows], textposition=outside,
                           hovertemplate=f"{name}, %{{y}}: %{{x}}% positive<extra></extra>")
    figure.update_layout(yaxis={"autorange": "reversed", "gridcolor": "white"}, xaxis={
        "range": [-10, 118], "tickvals": [0, 25, 50, 75, 100], "ticksuffix": "%", "gridcolor": "#e7ebf1", "zeroline": False})
    return figure


def score_columns(scores):
    """Precision, recall and F1 of the baseline (grey) and of our method (blue)."""
    figure = go.Figure()
    for score, colour in zip(scores, ("#8a94a3", POSITIVE)):
        names = ["Precision", "Recall", "F1"]
        figure.add_bar(x=names, y=[score[name] for name in names], name=score["Method"], width=0.24,
                       marker={"color": colour, "cornerradius": 4}, text=[f"{score[name]:.3f}" for name in names],
                       textposition="outside", hovertemplate="%{x}: %{y:.3f}<extra></extra>")
    figure.update_layout(barmode="group", bargap=0.4, yaxis={"visible": False, "range": [0, 1.02]})
    return figure
