import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Campaign ROI Analyzer", layout="wide")
st.title("Marketing Campaign ROI Analyzer")
st.markdown("Compare campaign performance and find your best investments.")

df = pd.read_csv("data/campaigns.csv")

# Calculate key metrics
df["ROI (%)"]  = ((df["revenue"] - df["budget"]) / df["budget"] * 100).round(1)
df["ROAS"]     = (df["revenue"] / df["budget"]).round(2)
df["CPA"]      = (df["budget"] / df["conversions"]).round(2)
df["CVR (%)"]  = (df["conversions"] / df["clicks"] * 100).round(2)

# Sidebar filter
channel = st.sidebar.selectbox("Filter by Channel", ["All"] + list(df["channel"].unique()))
if channel != "All":
    df = df[df["channel"] == channel]

# KPI summary
st.subheader("Overall Summary")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Budget",    f"₹{df['budget'].sum():,}")
col2.metric("Total Revenue",   f"₹{df['revenue'].sum():,}")
col3.metric("Avg ROI",         f"{df['ROI (%)'].mean():.1f}%")
col4.metric("Avg ROAS",        f"{df['ROAS'].mean():.2f}x")

st.subheader("Campaign Performance Table")

# Color-code ROI column
def highlight_roi(val):
    if val >= 200:   return "background-color:#d4edda"
    elif val >= 100: return "background-color:#fff3cd"
    else:            return "background-color:#f8d7da"

display_df = df[["campaign","channel","budget","revenue","ROI (%)","ROAS","CPA","CVR (%)"]].copy()
st.dataframe(
    display_df.style.map(highlight_roi, subset=["ROI (%)"]),
    use_container_width=True
)

st.subheader("Budget vs Revenue by Campaign")
fig_bar = px.bar(
    df, x="campaign", y=["budget","revenue"],
    barmode="group",
    labels={"value":"Amount (₹)","campaign":"Campaign"},
    color_discrete_sequence=["#c0392b","#27ae60"]
)
fig_bar.update_layout(xaxis_tickangle=-30)
st.plotly_chart(fig_bar, use_container_width=True)

st.subheader("ROI by Campaign")
fig_roi = px.bar(
    df.sort_values("ROI (%)", ascending=False),
    x="campaign", y="ROI (%)",
    color="ROI (%)",
    color_continuous_scale=["#e74c3c","#f39c12","#27ae60"],
    labels={"ROI (%)":"ROI (%)","campaign":"Campaign"}
)
fig_roi.add_hline(y=100, line_dash="dash", line_color="gray",
                  annotation_text="100% ROI baseline")
fig_roi.update_layout(xaxis_tickangle=-30)
st.plotly_chart(fig_roi, use_container_width=True)

st.subheader("ROAS vs CPA by Channel")
fig_scatter = px.scatter(
    df, x="CPA", y="ROAS", color="channel", size="budget",
    hover_name="campaign", text="campaign",
    color_discrete_sequence=["#2a78d6","#1baf7a","#eda100"]
)
fig_scatter.update_traces(textposition="top center")
st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("Best Performing Campaign")
best = df.loc[df["ROI (%)"].idxmax()]
st.success(f"🏆 **{best['campaign']}** has the highest ROI at **{best['ROI (%)']}%** "
           f"with a ROAS of **{best['ROAS']}x** — every ₹1 spent returned ₹{best['ROAS']}.")

st.subheader("Underperforming Campaigns")
under = df[df["ROI (%)"] < 100][["campaign","channel","ROI (%)","ROAS"]]
if len(under):
    st.warning("These campaigns returned less than 100% ROI — consider revising or cutting budget:")
    st.dataframe(under, use_container_width=True)
else:
    st.success("All campaigns are above 100% ROI!")