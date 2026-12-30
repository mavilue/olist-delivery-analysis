from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

HIGHLIGHT = "#3987e5"
NEUTRAL = "#7d8590"
TEXT = "#c9d1d9"
GRID = "#2d333b"
RANGES = ["On time", "1-3 days", "4-7 days", "8-14 days", "15+ days"]
CHART_HEIGHT = 300


def value_axis(**kwargs):
    """Numeric axis with light grid lines, shared by all charts."""
    return alt.Axis(
        grid=True,
        gridColor=GRID,
        domain=False,
        ticks=False,
        labelColor=TEXT,
        titleColor=TEXT,
        labelFontSize=12,
        titleFontSize=12,
        titleFontWeight="normal",
        **kwargs,
    )


def category_axis():
    return alt.Axis(
        labelAngle=0,
        grid=False,
        ticks=False,
        domainColor=NEUTRAL,
        labelColor=TEXT,
        titleColor=TEXT,
        labelFontSize=12,
        titleFontSize=12,
        titleFontWeight="normal",
    )


st.set_page_config(page_title="Olist Delivery Analysis", layout="wide")
st.html(
    """
    <style>
    .block-container {max-width: 1100px; padding-top: 3rem;}
    [data-testid="stMetricLabel"] {color: #9aa4af;}
    [data-testid="stMetricValue"] {font-weight: 600;}
    </style>
    """
)


@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent / "deliveries.csv")
    df["is_late"] = df["delay_days"] > 0
    df["status"] = df["is_late"].map({True: "Late", False: "On time"})
    df["delay_range"] = pd.cut(
        df["delay_days"],
        bins=[-float("inf"), 0, 3, 7, 14, float("inf")],
        labels=RANGES,
    ).astype(str)
    return df


def format_score(value):
    return "–" if pd.isna(value) else f"{value:.2f}"


def score_chart(data):
    scores = data.groupby("delay_range", as_index=False).agg(
        score=("review_score", "mean"), orders=("review_score", "size")
    )
    base = alt.Chart(scores).encode(
        x=alt.X(
            "delay_range:N",
            sort=RANGES,
            title="Delivery delay",
            axis=category_axis(),
        ),
        y=alt.Y(
            "score:Q",
            title="Average score",
            axis=value_axis(values=[0, 1, 2, 3, 4, 5]),
            scale=alt.Scale(domain=[0, 5]),
        ),
        tooltip=[
            alt.Tooltip("delay_range:N", title="Delay"),
            alt.Tooltip("score:Q", title="Average score", format=".2f"),
            alt.Tooltip("orders:Q", title="Orders", format=","),
        ],
    )
    bars = base.mark_bar(size=44).encode(
        color=alt.condition(
            alt.datum.delay_range == "On time", alt.value(NEUTRAL), alt.value(HIGHLIGHT)
        )
    )
    labels = base.mark_text(dy=-10, color=TEXT, fontSize=12).encode(
        text=alt.Text("score:Q", format=".2f")
    )
    return (bars + labels).properties(height=CHART_HEIGHT)


def stage_chart(data):
    stages = (
        data.groupby("status", as_index=False)[["seller_days", "carrier_days"]]
        .mean()
        .rename(columns={"seller_days": "Seller", "carrier_days": "Carrier"})
        .melt(id_vars="status", var_name="stage", value_name="days")
    )
    base = alt.Chart(stages).encode(
        x=alt.X(
            "stage:N",
            sort=["Seller", "Carrier"],
            title="Delivery stage",
            axis=category_axis(),
            scale=alt.Scale(paddingInner=0.4, paddingOuter=0.3),
        ),
        xOffset=alt.XOffset(
            "status:N", sort=["On time", "Late"], scale=alt.Scale(paddingInner=0.06)
        ),
        y=alt.Y(
            "days:Q",
            title="Average days",
            axis=value_axis(tickCount=6),
            scale=alt.Scale(domain=[0, stages["days"].max() * 1.12]),
        ),
        tooltip=[
            alt.Tooltip("stage:N", title="Stage"),
            alt.Tooltip("status:N", title="Delivery"),
            alt.Tooltip("days:Q", title="Average days", format=".1f"),
        ],
    )
    bars = base.mark_bar().encode(
        color=alt.Color(
            "status:N",
            scale=alt.Scale(domain=["On time", "Late"], range=[NEUTRAL, HIGHLIGHT]),
            legend=alt.Legend(title=None, orient="top", labelColor=TEXT, labelFontSize=12),
        )
    )
    labels = base.mark_text(dy=-10, color=TEXT, fontSize=12).encode(
        text=alt.Text("days:Q", format=".1f")
    )
    return (bars + labels).properties(height=CHART_HEIGHT)


def state_chart(data):
    by_state = data.groupby("customer_state", as_index=False).agg(
        late_rate=("is_late", "mean"),
        late_orders=("is_late", "sum"),
        total_orders=("is_late", "size"),
    )
    # Late orders above what the national late rate would predict
    by_state["extra_late"] = (
        by_state["late_orders"] - by_state["total_orders"] * data["is_late"].mean()
    )
    top = by_state.nlargest(8, "extra_late")
    base = alt.Chart(top).encode(
        x=alt.X(
            "extra_late:Q",
            title="Late orders above expected",
            axis=value_axis(tickCount=7),
            scale=alt.Scale(domain=[0, top["extra_late"].max() * 1.08]),
        ),
        y=alt.Y(
            "customer_state:N",
            sort=top["customer_state"].tolist(),
            title="Customer state",
            axis=category_axis(),
        ),
        tooltip=[
            alt.Tooltip("customer_state:N", title="State"),
            alt.Tooltip("late_rate:Q", title="Late rate", format=".1%"),
            alt.Tooltip("late_orders:Q", title="Late orders", format=","),
            alt.Tooltip("total_orders:Q", title="Total orders", format=","),
        ],
    )
    bars = base.mark_bar(size=20).encode(
        color=alt.condition(
            alt.datum.customer_state == "RJ", alt.value(HIGHLIGHT), alt.value(NEUTRAL)
        )
    )
    labels = base.mark_text(align="left", dx=8, color=TEXT, fontSize=12).encode(
        text=alt.Text("extra_late:Q", format=".0f")
    )
    return (bars + labels).properties(height=340)


df = load_data()

st.title("Olist Delivery Analysis")
st.write("How much do late deliveries hurt reviews, and where should the company act first?")

# Section 1: controlled by the state filter
heading_col, filter_col = st.columns([2, 1], vertical_alignment="bottom")
heading_col.markdown("### Delivery performance")
with filter_col:
    states = st.multiselect(
        "Customer state", sorted(df["customer_state"].unique()), placeholder="All states"
    )

filtered = df[df["customer_state"].isin(states)] if states else df
scores = filtered.groupby("status")["review_score"].mean()

metrics = {
    "Delivered orders": f"{len(filtered):,}",
    "Late delivery rate": f"{filtered['is_late'].mean():.1%}",
    "On-time order score": format_score(scores.get("On time")),
    "Late order score": format_score(scores.get("Late")),
}
for column, (label, value) in zip(st.columns(4), metrics.items()):
    column.metric(label, value, border=True)

left, right = st.columns(2)
with left.container(border=True):
    st.markdown("#### Average review score by delivery delay")
    st.caption("Scores range from 1 to 5")
    st.altair_chart(score_chart(filtered))
with right.container(border=True):
    st.markdown("#### Average delivery time by stage")
    st.caption("Seller: approval to dispatch. Carrier: dispatch to delivery.")
    st.altair_chart(stage_chart(filtered))

# Section 2: always compares every state
st.markdown("### National comparison")
with st.container(border=True):
    st.markdown("#### Late orders above expected, by state")
    st.caption(
        "Expected = the state's orders at the national late rate. RJ has the largest excess. "
        "Top 8 of all 27 states."
    )
    st.altair_chart(state_chart(df))

st.caption("Late = delivered after the estimated date. Data: Olist, via Kaggle.")