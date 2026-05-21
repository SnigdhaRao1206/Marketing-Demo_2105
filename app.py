import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data.agent_logic import (
    build_ad_copy_suggestions,
    build_segment_summary,
    get_underperforming_segments,
    recommend_budget_reallocation,
)
from data.data_generator import generate_marketing_data

st.set_page_config(
    page_title="Agentic Campaign Optimization Engine",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Agentic Campaign Optimization Engine")
st.markdown(
    """
    A workshop demo that shows how an AI agent monitors campaign performance,
    identifies troubled segments, rewrites ad copy, and reallocates budget for
    better marketing outcomes.
    """
)

@st.cache_data
def load_data(rows: int = 500) -> pd.DataFrame:
    """Generate or load dummy marketing campaign data."""
    return generate_marketing_data(num_rows=rows)

marketing_df = load_data(500)
segment_summary = build_segment_summary(marketing_df)
underperformers = get_underperforming_segments(segment_summary)
underperforming_segments = underperformers["Audience Segment"].tolist()
recommended_allocation = recommend_budget_reallocation(segment_summary)

page = st.sidebar.radio(
    "Workshop Pages",
    [
        "Campaign Dashboard",
        "Anomaly Detection",
        "Agentic Creative Optimization",
        "Budget Reallocation Engine",
    ],
)

if page == "Campaign Dashboard":
    st.header("Campaign Dashboard")
    st.markdown(
        """
        This is the dataset the agent is continuously monitoring. The charts
        show raw performance, while the agent looks for creatives and budgets
        that are not delivering the expected ROI.
        """
    )

    spend_conv_chart = px.scatter(
        segment_summary,
        x="Spend",
        y="Conversions",
        color="Platform",
        size="Impressions",
        hover_name="Audience Segment",
        title="Spend vs Conversions by Segment",
        template="plotly_white",
    )
    spend_conv_chart.update_layout(legend_title_text="Platform")

    cpa_chart = px.bar(
        segment_summary,
        x="Platform",
        y="CPA ($)",
        color="Platform",
        title="Average CPA by Platform",
        template="plotly_white",
    )

    col1, col2 = st.columns((2, 1))
    col1.plotly_chart(spend_conv_chart, use_container_width=True)
    col2.plotly_chart(cpa_chart, use_container_width=True)

    with st.expander("View segment performance summary"):
        summary_df = segment_summary.sort_values("ROAS", ascending=False).copy()
        summary_df["Spend"] = summary_df["Spend"].map("${:,.0f}".format)
        summary_df["CTR (%)"] = summary_df["CTR (%)"].map("{:.2f}%".format)
        summary_df["CPA ($)"] = summary_df["CPA ($)"].map("${:,.2f}".format)
        summary_df["ROAS"] = summary_df["ROAS"].map("{:.2f}".format)

        row_colors = [
            "#ffe6e6" if (row["CPA ($)"] > 50 or row["CTR (%)"] < 0.5) else "#ffffff"
            for _, row in segment_summary.sort_values("ROAS", ascending=False).iterrows()
        ]

        table = go.Figure(
            data=[
                go.Table(
                    header=dict(
                        values=[
                            "Audience Segment",
                            "Platform",
                            "Spend",
                            "Impressions",
                            "Clicks",
                            "Conversions",
                            "CTR (%)",
                            "CPA ($)",
                            "ROAS",
                        ],
                        fill_color="#0d47a1",
                        font=dict(color="white", size=12),
                    ),
                    cells=dict(
                        values=[
                            summary_df["Audience Segment"],
                            summary_df["Platform"],
                            summary_df["Spend"],
                            summary_df["Impressions"],
                            summary_df["Clicks"],
                            summary_df["Conversions"],
                            summary_df["CTR (%)"],
                            summary_df["CPA ($)"],
                            summary_df["ROAS"],
                        ],
                        fill_color=[row_colors] * 9,
                        align="left",
                    ),
                )
            ]
        )
        table.update_layout(margin=dict(l=0, r=0, t=20, b=0), height=520)
        st.plotly_chart(table, use_container_width=True)

elif page == "Anomaly Detection":
    st.header("Anomaly Detection")
    st.markdown(
        """
        The agent identifies segments with either a CPA above $50 or a CTR below 0.5%.
        These are the audiences it will flag for immediate optimization.
        """
    )

    total_alerts = len(underperformers)
    worst_offender = underperformers.iloc[0]

    st.metric("Underperforming segments detected", total_alerts)
    st.markdown(
        f"**Worst offender:** {worst_offender['Audience Segment']} — CPA ${worst_offender['CPA ($)']:.2f}, CTR {worst_offender['CTR (%)']:.2f}%"
    )

    display_df = underperformers.copy()
    display_df["Needs Attention"] = True

    display_df["Spend"] = display_df["Spend"].map("${:,.0f}".format)
    display_df["CTR (%)"] = display_df["CTR (%)"].map("{:.2f}%".format)
    display_df["CPA ($)"] = display_df["CPA ($)"].map("${:,.2f}".format)
    display_df["ROAS"] = display_df["ROAS"].map("{:.2f}".format)

    highlight_colors = ["#ffe3e3" for _ in range(len(display_df))]
    table = go.Figure(
        data=[
            go.Table(
                header=dict(
                    values=[
                        "Audience Segment",
                        "Platform",
                        "Spend",
                        "Impressions",
                        "Clicks",
                        "Conversions",
                        "CTR (%)",
                        "CPA ($)",
                        "ROAS",
                    ],
                    fill_color="#0d47a1",
                    font=dict(color="white", size=12),
                    align="left",
                ),
                cells=dict(
                    values=[
                        display_df["Audience Segment"],
                        display_df["Platform"],
                        display_df["Spend"],
                        display_df["Impressions"],
                        display_df["Clicks"],
                        display_df["Conversions"],
                        display_df["CTR (%)"],
                        display_df["CPA ($)"],
                        display_df["ROAS"],
                    ],
                    fill_color=[highlight_colors] * 9,
                    align="left",
                    font=dict(size=11),
                ),
            )
        ]
    )
    table.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=520)
    st.plotly_chart(table, use_container_width=True)

    with st.expander("Why these segments are flagged"):
        st.write(
            "Underperforming segments are evaluated using high CPA and low CTR. The agent prioritizes these audiences for creative refresh and budget reduction."
        )

elif page == "Agentic Creative Optimization":
    st.header("Agentic Creative Optimization")
    st.markdown(
        """
        Choose a flagged segment and let the simulated AI agent analyze the performance
        and propose fresh, targeted headline + primary text variants.
        """
    )

    if not underperforming_segments:
        st.success("No underperforming segments found in the current dataset.")
    else:
        selected_segment = st.selectbox(
            "Select an underperforming segment",
            underperforming_segments,
        )

        snapshot = underperformers.set_index("Audience Segment").loc[selected_segment]
        st.write(
            f"**Current performance for {selected_segment}:** CPA ${snapshot['CPA ($)']:.2f}, CTR {snapshot['CTR (%)']:.2f}%, ROAS {snapshot['ROAS']:.2f}"
        )

        if st.button("Run AI Agent"):
            with st.spinner("Agent is analyzing the campaign and crafting copy..."):
                time.sleep(1.5)
            response = build_ad_copy_suggestions(
                selected_segment,
                {
                    "CPA ($)": snapshot["CPA ($)"],
                    "CTR (%)": snapshot["CTR (%)"],
                    "ROAS": snapshot["ROAS"],
                },
            )

            st.markdown("### Agent Analysis")
            st.info(response["analysis"])

            for idx, variant in enumerate(response["variants"], start=1):
                with st.container():
                    st.markdown(f"#### Variant {idx}")
                    st.markdown(f"**Headline:** {variant['Headline']}")
                    st.markdown(f"**Primary Text:** {variant['Primary Text']}")

        with st.expander("Segment performance details"):
            st.write(snapshot.to_frame().style.format({
                "Spend": "${:,.0f}",
                "CTR (%)": "{:.2f}%",
                "CPA ($)": "${:.2f}",
                "ROAS": "{:.2f}",
            }))

elif page == "Budget Reallocation Engine":
    st.header("Budget Reallocation Engine")
    st.markdown(
        """
        The agent recommends moving budget away from the weakest segments and into the top three performers,
        then projects the expected conversion improvement from that shift.
        """
    )

    total_before = segment_summary["Spend"].sum()
    total_after = recommended_allocation["Recommended Spend"].sum()
    projected_conversions = int(recommended_allocation["Projected Conversions"].sum())
    current_conversions = int(recommended_allocation["Current Conversions"].sum())
    conversion_gain = projected_conversions - current_conversions

    st.markdown(
        f"""
        **Projected conversions after reallocation:** {projected_conversions:,}
        **Expected lift:** {conversion_gain:+,} conversions
        """
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Total spend today", f"${total_before:,.0f}")
    c2.metric("Total recommended spend", f"${total_after:,.0f}")
    c3.metric("Projected conversion lift", f"{conversion_gain:,}")

    current_table = recommended_allocation[
        ["Audience Segment", "Spend", "Recommended Spend", "Current Conversions", "Projected Conversions", "Conversion Delta"]
    ].sort_values("Conversion Delta")

    left, right = st.columns(2)
    with left:
        st.subheader("Current Budget Allocation")
        st.dataframe(
            current_table[["Audience Segment", "Spend", "Current Conversions"]]
            .rename(columns={"Spend": "Current Spend"})
            .style.format({"Current Spend": "${:,.0f}"}),
            use_container_width=True,
        )

    with right:
        st.subheader("Agent Recommended Allocation")
        st.dataframe(
            current_table[["Audience Segment", "Recommended Spend", "Projected Conversions", "Conversion Delta"]]
            .style.format(
                {"Recommended Spend": "${:,.0f}", "Conversion Delta": "+{:,}"}
            ),
            use_container_width=True,
        )

    with st.expander("How the agent reallocates budget"):
        st.write(
            "The agent reduces spend by 20% on flagged underperforming segments, and re-invests that budget into the top three most efficient segments. "
            "The projected conversions are calculated using each segment's historical conversion rate."
        )
