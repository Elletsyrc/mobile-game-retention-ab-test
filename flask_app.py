"""Flask dashboard. Run: py flask_app.py  then open http://127.0.0.1:5000"""
import json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.offline import get_plotlyjs
from flask import Flask, Response, jsonify, render_template, request
from ab_test import clean, split_is_off, analyze, aa_test, bootstrap, verdict

A, B, GOLD, PURPLE = "#2d936c", "#5fad41", "#bfae48", "#391463"
COLORS = {"A": A, "B": B}
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

def style(fig):
    fig.update_layout(template="plotly_white", margin=dict(l=40, r=15, t=15, b=35),
                      legend=dict(orientation="h", y=-0.15, x=0), font_color="#1d1233")
    return json.loads(fig.to_json())

def hist(r):
    counts, edges = np.histogram(r["diffs"] * 100, bins=36)
    fig = go.Figure(go.Bar(x=(edges[:-1] + edges[1:]) / 2, y=counts, marker_color=GOLD))
    fig.add_vline(x=0, line_dash="dash", line_color="#1d1233")
    fig.add_vrect(x0=r["low"] * 100, x1=r["high"] * 100, fillcolor=A, opacity=0.12, line_width=0,
                  annotation_text=f"95% CI [{r['low']*100:+.1f}, {r['high']*100:+.1f}]")
    fig.add_vline(x=r["diff"] * 100, line_color=PURPLE, annotation_text=f"Diff {r['diff']*100:+.1f}",
                  annotation_position="bottom right")
    fig.update_layout(bargap=0.15, xaxis_title="B minus A (points), 10,000 resamples")
    return style(fig)

def charts(df):
    days = [d for d in (1, 3, 7, 14) if f"retention_{d}" in df]
    labels = [f"Day {d}" for d in days]
    rates = df.groupby("version")[[f"retention_{d}" for d in days]].mean() * 100
    sizes = df.version.value_counts()
    has = lambda *c: all(x in df for x in c)
    bar = go.Figure([go.Bar(name=f"Version {v}", x=labels, y=rates.loc[v], marker_color=COLORS[v],
                            text=rates.loc[v].round(1), textposition="outside") for v in "AB"])
    line = go.Figure([go.Scatter(name=f"Version {v}", x=labels, y=rates.loc[v], line_color=COLORS[v]) for v in "AB"])
    funnel = go.Figure([go.Funnel(name=v, y=["Installed"] + labels, marker_color=COLORS[v],
        x=[int(sizes[v])] + [int(df.loc[df.version == v, f"retention_{d}"].sum()) for d in days]) for v in "AB"])
    box = go.Figure([go.Box(name=v, marker_color=COLORS[v], y=100 * bootstrap(
        np.zeros(sizes[v]), df.loc[df.version == v, "retention_7"].to_numpy())) for v in "AB"])
    out = {"bar": style(bar), "line": style(line), "funnel": style(funnel), "box": style(box),
           "hist": hist(analyze(df, "retention_7")), "aa": hist(aa_test(df, "retention_7"))}
    if has("install_date"):
        daily = df.groupby(["install_date", "version"]).size().reset_index(name="players")
        out["area"] = style(px.area(daily, x="install_date", y="players", color="version", color_discrete_map=COLORS))
    if has("device"):
        g = df.groupby(["version", "device"]).retention_7.sum()
        part = (g["B"] / sizes["B"]).sub(g["A"] / sizes["A"], fill_value=0) * 100
        a7 = rates.loc["A", "retention_7"]
        out["waterfall"] = style(go.Figure(go.Waterfall(
            x=["A day 7"] + list(part.index) + ["B day 7"], y=[a7] + list(part) + [0],
            measure=["absolute"] + ["relative"] * len(part) + ["total"], increasing_marker_color=B,
            decreasing_marker_color=GOLD, totals_marker_color=PURPLE)))
    if has("channel"):
        out["pie"] = style(px.pie(df, names="channel", color_discrete_sequence=[PURPLE, A, GOLD, B]))
    if has("device", "channel"):
        out["treemap"] = style(px.treemap(df, path=["device", "channel"], color_discrete_sequence=[PURPLE, A, GOLD]))
    if has("country"):
        t = df.pivot_table(index="country", columns="version", values="retention_7")
        change = ((t["B"] - t["A"]) * 100).rename("points").reset_index()
        out["map"] = style(px.choropleth(change, locations="country", color="points",
                           color_continuous_midpoint=0, color_continuous_scale=[GOLD, "#eee", A]))
    if has("country", "device"):
        t = df.pivot_table(index="country", columns=["device", "version"], values="retention_7")
        diff = (t.xs("B", axis=1, level=1) - t.xs("A", axis=1, level=1)) * 100
        out["heat"] = style(px.imshow(diff, text_auto=".1f", aspect="auto", color_continuous_midpoint=0,
                                      color_continuous_scale=[GOLD, "#fff", A]))
    if has("sessions", "minutes"):
        out["scatter"] = style(px.scatter(df.sample(min(1500, len(df)), random_state=1), x="sessions",
                               y="minutes", color="version", color_discrete_map=COLORS, opacity=0.5))
    if has("sessions", "minutes", "level"):
        m = df.groupby("version")[["sessions", "minutes", "level"]].mean()
        index = m / m.loc["A"] * 100
        out["radar"] = style(go.Figure([go.Scatterpolar(name=v, line_color=COLORS[v],
            theta=list(m.columns) + ["sessions"], r=list(index.loc[v]) + [index.loc[v].iloc[0]]) for v in "AB"]))
    return out

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/plotly.js")
def plotly_js():
    return Response(get_plotlyjs(), mimetype="application/javascript")

@app.post("/analyze")
def run():
    try:
        file = request.files["file"]
        raw = pd.read_csv(file) if file.filename.lower().endswith(".csv") else pd.read_excel(file)
        df = clean(raw)
        extra = ["retention_3", "retention_14", "install_date", "country", "device", "channel",
                 "sessions", "minutes", "level"]
        df = df.join(raw.loc[df.index, [c for c in extra if c in raw.columns]])
        r = {d: analyze(df, f"retention_{d}") for d in (1, 7)}
        off = bool(split_is_off(df))
        title, why = ("Hold the decision", "The split is far from 50/50.") if off else verdict(
            r[7], float(request.form.get("min_effect", 1)) / 100)
        stats = {d: {k: float(v) for k, v in x.items() if k != "diffs"} for d, x in r.items()}
        sizes = df.version.value_counts()
        return jsonify(total=len(df), a=int(sizes["A"]), b=int(sizes["B"]), stats=stats, title=title,
                       why=why, share=float((r[7]["diffs"] <= 0).mean()), figs=charts(df))
    except Exception as e:
        return jsonify(error=f"Could not use this file. {e}"), 400

if __name__ == "__main__":
    app.run()
