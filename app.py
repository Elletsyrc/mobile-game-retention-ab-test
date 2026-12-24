"""Dashboard. Run: py -m streamlit run app.py"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ab_test import clean, split_is_off, analyze, aa_test, verdict

AUTHOR = "Crystelle Villanueva"
A, B, GOLD, PURPLE, INK = "#2d936c", "#5fad41", "#bfae48", "#391463", "#3a0842"
COLORS = {"A": A, "B": B}

st.set_page_config(page_title="GameTest Analytics", page_icon="🎮", layout="wide")
st.markdown("""<style>
.stApp{background:#3a0842}
[data-testid="stSidebar"]{background:#391463}
[class*="st-key-card"]{background:#fff;border-radius:10px;padding:12px}
.card{background:#fff;color:#3a0842;border-radius:10px;border-top:6px solid;padding:14px;min-height:150px;margin-bottom:12px}
.card b{display:block;font-size:2rem}
.hop{display:inline-block;font-size:2rem;animation:hop 1.6s ease-in-out infinite}
@keyframes hop{50%{transform:translateY(-10px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>""", unsafe_allow_html=True)

st.sidebar.title("🎮 GameTest Analytics")
page = st.sidebar.radio("Page", ["Home", "Overview", "Retention", "Bootstrap", "Cohorts", "Export"])
file = st.sidebar.file_uploader("Import player data", type=["csv", "xlsx"])
min_effect = st.sidebar.number_input("Day-7 gain that matters (points)", 0.1, 10.0, 1.0, 0.1) / 100
st.title("Mobile game A/B test: retention")

def card(column, title, value, note, color):
    column.markdown(f"<div class='card' style='border-color:{color}'>{title}<b>{value}</b>{note}</div>",
                    unsafe_allow_html=True)

def show(column, fig, title, key):
    fig.update_layout(title=title, template="plotly_white", paper_bgcolor="#fff", plot_bgcolor="#fff",
                      font_color=INK, height=360, margin=dict(l=20, r=20, t=50, b=20),
                      legend=dict(orientation="h", y=-0.2))
    with column.container(key=f"card_{key}"):
        st.plotly_chart(fig, theme=None, key=key)

if page == "Home":
    hop = "".join(f"<span class='hop' style='animation-delay:{i/6}s'>{x}</span>" for i, x in enumerate("🎮🕹️👾🏆🎲"))
    st.markdown(f"{hop}\n## Did the update keep players around longer?\nBy {AUTHOR}", unsafe_allow_html=True)
    st.markdown("""**Purpose:** tell a real effect apart from random noise.

**Uses:** testing updates, tutorials, rewards and difficulty changes.

**Real-life value:** apps, shops and schools can check a change before keeping it.

**Tutorial:** import a file in the sidebar, then open Overview, Retention, Bootstrap, Cohorts and Export.""")
    # Colour palette swatches
    st.markdown('<div style="display:flex;border-radius:8px;overflow:hidden"><div style="flex:1;background:#bfae48;color:#fff;padding:38px 4px 8px;text-align:center;font:13px sans-serif">#bfae48</div><div style="flex:1;background:#5fad41;color:#fff;padding:38px 4px 8px;text-align:center;font:13px sans-serif">#5fad41</div><div style="flex:1;background:#2d936c;color:#fff;padding:38px 4px 8px;text-align:center;font:13px sans-serif">#2d936c</div><div style="flex:1;background:#391463;color:#fff;padding:38px 4px 8px;text-align:center;font:13px sans-serif">#391463</div><div style="flex:1;background:#3a0842;color:#fff;padding:38px 4px 8px;text-align:center;font:13px sans-serif">#3a0842</div></div>',
                unsafe_allow_html=True)
    st.stop()

if not file:
    st.info("Import a CSV or Excel file in the sidebar to see results.")
    st.stop()
try:
    raw = pd.read_csv(file) if file.name.lower().endswith(".csv") else pd.read_excel(file)
    df = clean(raw)
except Exception as e:
    st.error(f"Could not use this file. {e}")
    st.stop()

extra = ["retention_3", "retention_14", "install_date", "country", "device", "channel", "sessions", "minutes", "level"]
df = df.join(raw.loc[df.index, [c for c in extra if c in raw.columns]])
days = [d for d in (1, 3, 7, 14) if f"retention_{d}" in df]
labels = [f"Day {d}" for d in days]
rates = df.groupby("version")[[f"retention_{d}" for d in days]].mean() * 100
sizes = df.version.value_counts()
r1, r7 = analyze(df, "retention_1"), analyze(df, "retention_7")

def has(*columns):
    missing = [c for c in columns if c not in df]
    if missing:
        st.caption(f"Add {', '.join(missing)} to your file to see this chart.")
    return not missing

def histogram(r, title, column, key):
    fig = go.Figure(go.Histogram(x=r["diffs"] * 100, nbinsx=50, marker_color=GOLD))
    fig.add_vline(x=0, line_color=INK, line_width=3, line_dash="dash")
    for edge in (r["low"], r["high"]):
        fig.add_vline(x=edge * 100, line_color=PURPLE)
    fig.update_xaxes(title="B minus A (points)")
    show(column, fig, title, key)

if split_is_off(df):
    st.error("The groups are far from 50/50. Fix player assignment before trusting these results.")

if page == "Overview":
    c = st.columns(4)
    card(c[0], "Total players", f"{len(df):,}", f"A: {sizes['A']:,} · B: {sizes['B']:,}", PURPLE)
    for col, day, r, color in ((c[1], 1, r1, A), (c[2], 7, r7, B)):
        card(col, f"Day {day} retention (B)", f"{r['b']:.1%}", f"A: {r['a']:.1%} · change {r['diff']*100:+.1f} points", color)
    card(c[3], "Resamples where B ≤ A (day 7)", f"{(r7['diffs'] <= 0).mean():.3f}", "10,000 bootstrap resamples", GOLD)
    c = st.columns(3)
    fig = go.Figure([go.Bar(name=v, x=labels, y=rates.loc[v], marker_color=COLORS[v],
                            text=rates.loc[v].round(1), textposition="outside") for v in "AB"])
    show(c[0], fig, "Bar: retention by version (%)", "bar")
    histogram(r7, "Histogram: day-7 differences", c[1], "hist")
    fig = go.Figure([go.Scatter(name=v, x=labels, y=rates.loc[v], line_color=COLORS[v]) for v in "AB"])
    show(c[2], fig, "Line: how retention fades (%)", "line")
    title, why = ("Hold the decision", "Fix group assignment first.") if split_is_off(df) else verdict(r7, min_effect)
    card(st, "Result", title, f"{why} 95% interval: {r7['low']*100:+.1f} to {r7['high']*100:+.1f} points.", GOLD)

elif page == "Retention":
    c = st.columns(3)
    if has("install_date"):
        daily = df.groupby(["install_date", "version"]).size().reset_index(name="players")
        show(c[0], px.area(daily, x="install_date", y="players", color="version", color_discrete_map=COLORS),
             "Area: installs over time", "area")
    fig = go.Figure([go.Funnel(name=v, y=["Installed"] + labels, marker_color=COLORS[v],
                               x=[sizes[v]] + [int(df.loc[df.version == v, f"retention_{d}"].sum()) for d in days])
                     for v in "AB"])
    show(c[1], fig, "Funnel: where players drop off", "funnel")
    if has("device"):
        g = df.groupby(["version", "device"]).retention_7.sum()
        part = (g["B"] / sizes["B"]).sub(g["A"] / sizes["A"], fill_value=0) * 100
        fig = go.Figure(go.Waterfall(x=["A day 7"] + list(part.index) + ["B day 7"],
                                     y=[r7["a"] * 100] + list(part) + [0],
                                     measure=["absolute"] + ["relative"] * len(part) + ["total"],
                                     increasing_marker_color=B, decreasing_marker_color=GOLD,
                                     totals_marker_color=PURPLE))
        show(c[2], fig, "Waterfall: change by device (points)", "waterfall")

elif page == "Bootstrap":
    c = st.columns(2)
    fig = go.Figure()
    for v in "AB":
        x = df.loc[df.version == v, "retention_7"]
        import numpy as np; from ab_test import bootstrap  # resample one version alone
        noise = bootstrap(np.zeros(len(x)), x.to_numpy())  # minus zero leaves the rate
        fig.add_box(name=v, y=noise * 100, marker_color=COLORS[v])
    show(c[0], fig, "Box: uncertainty in each day-7 rate (%)", "box")
    histogram(aa_test(df, "retention_7"), "Histogram: A/A test (pure noise)", c[1], "aa")

elif page == "Cohorts":
    c = st.columns(2)
    if has("channel"):
        show(c[0], px.pie(df, names="channel", color_discrete_sequence=[PURPLE, A, GOLD, B]),
             "Pie: where players came from", "pie")
    if has("device", "channel"):
        show(c[1], px.treemap(df, path=["device", "channel"], color_discrete_sequence=[PURPLE, A, GOLD]),
             "Treemap: audience size by group", "treemap")
    if has("country", "device"):
        t = df.pivot_table(index="country", columns=["device", "version"], values="retention_7")
        diff = (t.xs("B", axis=1, level=1) - t.xs("A", axis=1, level=1)) * 100
        show(c[0], px.imshow(diff, text_auto=".1f", color_continuous_midpoint=0,
                             color_continuous_scale=[GOLD, "#ffffff", A]), "Heatmap: change by country and device", "heat")
    if has("country"):
        t = df.pivot_table(index="country", columns="version", values="retention_7")
        change = ((t["B"] - t["A"]) * 100).rename("points").reset_index()
        show(c[1], px.choropleth(change, locations="country", color="points", color_continuous_midpoint=0,
                                 color_continuous_scale=[GOLD, "#eeeeee", A]), "Map: day-7 change by country", "map")
    if has("sessions", "minutes"):
        some = df.sample(min(1500, len(df)), random_state=1)
        show(c[0], px.scatter(some, x="sessions", y="minutes", color="version", color_discrete_map=COLORS,
                              opacity=0.5), "Scatter: sessions and playtime", "scatter")
    if has("sessions", "minutes", "level"):
        m = df.groupby("version")[["sessions", "minutes", "level"]].mean()
        index = m / m.loc["A"] * 100
        fig = go.Figure([go.Scatterpolar(name=v, theta=list(m.columns) + ["sessions"], line_color=COLORS[v],
                                         r=list(index.loc[v]) + [index.loc[v].iloc[0]]) for v in "AB"])
        show(c[1], fig, "Radar: engagement (A = 100)", "radar")
    st.caption("Small groups are noisy. Treat cohort gaps as leads to test, not as proof.")

else:
    report = pd.DataFrame([{"day": d, "A": r["a"], "B": r["b"], "difference": r["diff"],
                            "low_95": r["low"], "high_95": r["high"]} for d, r in ((1, r1), (7, r7))])
    with st.container(key="card_report"):
        st.table(report)
    st.download_button("Download report (CSV)", report.to_csv(index=False), "ab_report.csv", "text/csv")
