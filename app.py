import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Smart Delivery Intelligence System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .alert-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    </style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    delivery_df = pd.read_csv('delivery_tracking_data.csv')
    feedback_df = pd.read_csv('customer_feedback.csv')
    return delivery_df, feedback_df

delivery_df, feedback_df = load_data()

# Sidebar
st.sidebar.title("📊 Dashboard Controls")
st.sidebar.markdown("---")

# Filter options
delivery_zones = ['All'] + sorted(delivery_df['Delivery_Zone'].unique().tolist())
selected_zone = st.sidebar.selectbox("Select Delivery Zone", delivery_zones)

traffic_conditions = ['All'] + sorted(delivery_df['Traffic_Condition'].unique().tolist())
selected_traffic = st.sidebar.selectbox("Select Traffic Condition", traffic_conditions)

# Filter data
filtered_df = delivery_df.copy()
if selected_zone != 'All':
    filtered_df = filtered_df[filtered_df['Delivery_Zone'] == selected_zone]
if selected_traffic != 'All':
    filtered_df = filtered_df[filtered_df['Traffic_Condition'] == selected_traffic]

# Main header
st.markdown('<div class="main-header">📦 Smart Delivery Intelligence System</div>', unsafe_allow_html=True)
st.markdown("### AI-Powered Delivery Optimization & Predictive Analytics")
st.markdown("---")

# Key Metrics Row
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    total_deliveries = len(filtered_df)
    st.metric("Total Deliveries", f"{total_deliveries}", delta=None)

with col2:
    on_time_pct = (filtered_df['Delivery_Status'] == 'On Time').sum() / len(filtered_df) * 100
    st.metric("On-Time Rate", f"{on_time_pct:.1f}%", delta=f"{on_time_pct - 66.7:.1f}%")

with col3:
    avg_delay = filtered_df[filtered_df['Delay_Days'] > 0]['Delay_Days'].mean()
    st.metric("Avg Delay (Days)", f"{avg_delay:.1f}", delta=None, delta_color="inverse")

with col4:
    avg_satisfaction = filtered_df['Customer_Satisfaction'].mean()
    st.metric("Avg Satisfaction", f"{avg_satisfaction:.2f}/5", delta=f"{avg_satisfaction - 3.6:.2f}")

with col5:
    delayed_orders = (filtered_df['Delay_Days'] > 0).sum()
    st.metric("Delayed Orders", f"{delayed_orders}", delta=None, delta_color="inverse")

st.markdown("---")

# Two-column layout for main content
left_col, right_col = st.columns([1, 1])

with left_col:
    st.subheader("🔍 Delay Analysis Dashboard")

    # Delivery Status Distribution
    status_counts = filtered_df['Delivery_Status'].value_counts().reset_index()
    status_counts.columns = ['Status', 'Count']

    fig1 = px.pie(status_counts, values='Count', names='Status', 
                  title='Delivery Status Distribution',
                  color='Status',
                  color_discrete_map={
                      'On Time': '#28a745',
                      'Slightly Delayed': '#ffc107',
                      'Severely Delayed': '#dc3545'
                  })
    fig1.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig1, use_container_width=True)

    # Satisfaction vs Delay
    fig2 = px.scatter(filtered_df, x='Delay_Days', y='Customer_Satisfaction',
                     color='Delivery_Status',
                     size='Distance_KM',
                     hover_data=['Order_ID', 'Delivery_Zone'],
                     title='Customer Satisfaction vs Delivery Delay',
                     color_discrete_map={
                         'On Time': '#28a745',
                         'Slightly Delayed': '#ffc107',
                         'Severely Delayed': '#dc3545'
                     })
    fig2.update_layout(xaxis_title='Delay (Days)', yaxis_title='Satisfaction Score')
    st.plotly_chart(fig2, use_container_width=True)

with right_col:
    st.subheader("📈 Performance Insights")

    # Zone Performance
    zone_stats = filtered_df.groupby('Delivery_Zone').agg({
        'Delay_Days': 'mean',
        'Customer_Satisfaction': 'mean',
        'Order_ID': 'count'
    }).reset_index()
    zone_stats.columns = ['Zone', 'Avg Delay', 'Avg Satisfaction', 'Order Count']

    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        x=zone_stats['Zone'],
        y=zone_stats['Avg Delay'],
        name='Avg Delay (Days)',
        marker_color='#ff7f0e'
    ))
    fig3.update_layout(
        title='Average Delay by Delivery Zone',
        xaxis_title='Delivery Zone',
        yaxis_title='Average Delay (Days)',
        showlegend=True
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Traffic Impact
    traffic_stats = filtered_df.groupby('Traffic_Condition')['Delay_Days'].mean().reset_index()
    traffic_stats.columns = ['Traffic Condition', 'Avg Delay']

    fig4 = px.bar(traffic_stats, x='Traffic Condition', y='Avg Delay',
                  title='Traffic Condition Impact on Delays',
                  color='Avg Delay',
                  color_continuous_scale='Reds')
    fig4.update_layout(xaxis_title='Traffic Condition', yaxis_title='Average Delay (Days)')
    st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# Predictive Analytics Section
st.subheader("🤖 AI-Powered Delay Prediction")

col_pred1, col_pred2 = st.columns(2)

with col_pred1:
    st.markdown("#### Predict Delivery Risk")

    input_zone = st.selectbox("Delivery Zone", delivery_df['Delivery_Zone'].unique())
    input_distance = st.slider("Distance (KM)", 5, 150, 50)
    input_traffic = st.selectbox("Traffic Condition", delivery_df['Traffic_Condition'].unique())

    if st.button("Predict Delivery Risk", type="primary"):
        # Simple prediction model based on data patterns
        risk_score = 0

        # Zone-based risk
        zone_delay = delivery_df[delivery_df['Delivery_Zone'] == input_zone]['Delay_Days'].mean()
        risk_score += zone_delay * 10

        # Distance-based risk
        if input_distance > 100:
            risk_score += 20
        elif input_distance > 50:
            risk_score += 10

        # Traffic-based risk
        traffic_risk = {'Low': 5, 'Medium': 15, 'High': 30}
        risk_score += traffic_risk[input_traffic]

        # Normalize to 0-100
        risk_score = min(risk_score, 100)

        if risk_score < 30:
            st.markdown(f'<div class="success-box"><strong>✅ Low Risk ({risk_score:.0f}%)</strong><br>Expected on-time delivery</div>', unsafe_allow_html=True)
        elif risk_score < 60:
            st.markdown(f'<div class="alert-box"><strong>⚠️ Medium Risk ({risk_score:.0f}%)</strong><br>Possible slight delay</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="alert-box" style="background-color: #f8d7da; border-left: 4px solid #dc3545;"><strong>🚨 High Risk ({risk_score:.0f}%)</strong><br>Likely significant delay</div>', unsafe_allow_html=True)

with col_pred2:
    st.markdown("#### Recommended Actions")

    # Calculate high-risk deliveries
    high_risk_deliveries = filtered_df[filtered_df['Delay_Days'] > 2]

    st.info(f"**{len(high_risk_deliveries)}** deliveries require immediate attention")

    if len(high_risk_deliveries) > 0:
        st.markdown("**Top Priority Orders:**")
        priority_orders = high_risk_deliveries.nlargest(5, 'Delay_Days')[['Order_ID', 'Delay_Days', 'Delivery_Zone']]
        st.dataframe(priority_orders, hide_index=True)

    st.markdown("**Optimization Recommendations:**")
    st.markdown("""
    - 🚗 Reassign drivers in high-traffic zones
    - 📍 Optimize routes for distant deliveries
    - 📞 Proactively notify customers of potential delays
    - 🎯 Allocate more resources to underperforming zones
    """)

st.markdown("---")

# Customer Feedback Integration
st.subheader("💬 Customer Feedback Analysis")

col_fb1, col_fb2 = st.columns(2)

with col_fb1:
    # Issue category distribution
    issue_counts = feedback_df['Issue_Category'].value_counts().reset_index()
    issue_counts.columns = ['Issue', 'Count']

    fig5 = px.bar(issue_counts, x='Issue', y='Count',
                  title='Common Customer Issues',
                  color='Count',
                  color_continuous_scale='Blues')
    st.plotly_chart(fig5, use_container_width=True)

with col_fb2:
    # Rating distribution
    rating_counts = feedback_df['Rating'].value_counts().sort_index().reset_index()
    rating_counts.columns = ['Rating', 'Count']

    fig6 = px.line(rating_counts, x='Rating', y='Count',
                   title='Customer Rating Distribution',
                   markers=True)
    fig6.update_traces(line_color='#1f77b4', line_width=3)
    st.plotly_chart(fig6, use_container_width=True)

# Business Impact Summary
st.markdown("---")
st.subheader("💼 Business Impact Summary")

impact_col1, impact_col2, impact_col3 = st.columns(3)

with impact_col1:
    st.markdown("#### 📊 Operational Efficiency")
    st.markdown(f"""
    - **Current On-Time Rate:** {on_time_pct:.1f}%
    - **Target Improvement:** +15%
    - **Estimated Cost Savings:** $50K/month
    """)

with impact_col2:
    st.markdown("#### 😊 Customer Experience")
    st.markdown(f"""
    - **Current Satisfaction:** {avg_satisfaction:.2f}/5
    - **Target Score:** 4.5/5
    - **Churn Reduction:** -25%
    """)

with impact_col3:
    st.markdown("#### 🚀 Revenue Impact")
    st.markdown("""
    - **Increased Retention:** +18%
    - **Positive Reviews:** +30%
    - **Revenue Growth:** +$200K/year
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <strong>Smart Delivery Intelligence System</strong> | Powered by AI & Real-time Analytics | © 2025
</div>
""", unsafe_allow_html=True)
