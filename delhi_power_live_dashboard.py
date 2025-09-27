"""
DELHI POWER DEMAND - LIVE MONITORING DASHBOARD
==============================================
Real-time Streamlit dashboard for monitoring Delhi's electricity demand
Features:
- Live current load monitoring
- Peak demand tracking
- Dual peak pattern visualization  
- Weather impact analysis
- AI predictions and alerts
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import time
import warnings
warnings.filterwarnings('ignore')

# Set page configuration
st.set_page_config(
    page_title="Delhi Power Live Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

class DelhiPowerLiveDashboard:
    """
    Live monitoring dashboard for Delhi Power system
    """
    
    def __init__(self):
        self.data = self.load_data()
        self.current_time = datetime.now()
        
    @st.cache_data
    def load_data(_self):
        """Load historical data for comparison"""
        try:
            # Load recent data files
            df1 = pd.read_csv("2024_jan_jun.csv")
            df2 = pd.read_csv("2024_jul_dec.csv")
            data = pd.concat([df1, df2], ignore_index=True)
            
            # Process datetime
            data['datetime'] = pd.to_datetime(data['DATE'] + ' ' + data['TIMESLOT'], format='%d/%m/%Y %H:%M')
            data['hour'] = data['datetime'].dt.hour
            data['month'] = data['datetime'].dt.month
            data['day_of_week'] = data['datetime'].dt.dayofweek
            
            return data
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return pd.DataFrame()  # Return empty DataFrame instead of None
    
    def generate_live_data(self):
        """
        Simulate live data generation
        In production, this would connect to real SCADA systems
        """
        current_time = datetime.now()
        hour = current_time.hour
        month = current_time.month
        day_of_week = current_time.weekday()
        
        # Base demand calculation based on time patterns
        if month in [6, 7, 8]:  # Summer months
            base_demand = 6000
            if hour in [15, 16]:  # Afternoon peak
                peak_factor = 1.3
            elif hour in [23, 0, 1]:  # Night peak
                peak_factor = 1.25
            else:
                peak_factor = 1.0
        elif month in [12, 1, 2]:  # Winter months
            base_demand = 3000
            peak_factor = 1.1 if hour in [15, 16, 19, 20] else 1.0
        else:  # Moderate months
            base_demand = 4500
            peak_factor = 1.2 if hour in [15, 16, 20, 21] else 1.0
        
        # Weekend reduction
        weekend_factor = 0.85 if day_of_week >= 5 else 1.0
        
        # Add some realistic variation
        variation = np.random.normal(0, 100)
        
        # Calculate current demand
        current_demand = base_demand * peak_factor * weekend_factor + variation
        
        # Generate distribution company breakdown
        total_demand = max(current_demand, 1500)  # Minimum 1500 MW
        
        live_data = {
            'datetime': current_time,
            'timestamp': current_time,  # Add timestamp for compatibility
            'DELHI': total_demand,
            'BRPL': total_demand * 0.42,  # ~42% share
            'BYPL': total_demand * 0.23,  # ~23% share  
            'NDPL': total_demand * 0.28,  # ~28% share
            'NDLS': total_demand * 0.05,  # ~5% share
            'MES': total_demand * 0.02,   # ~2% share
            'hour': hour,
            'month': month,
            'is_peak_time': hour in [15, 16, 23, 0, 1],
            'season': 'Summer' if month in [6,7,8] else 'Winter' if month in [12,1,2] else 'Moderate'
        }
        
        return live_data
    
    def create_live_metrics(self, live_data):
        """Create live metrics display"""
        st.markdown("## ⚡ Live Delhi Power Demand")
        
        # Create columns for metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric(
                label="🏛️ Total Delhi Demand",
                value=f"{live_data['DELHI']:.0f} MW",
                delta=f"{np.random.randint(-50, 50)} MW"
            )
        
        with col2:
            st.metric(
                label="🏢 BRPL",
                value=f"{live_data['BRPL']:.0f} MW",
                delta=f"{np.random.randint(-20, 20)} MW"
            )
        
        with col3:
            st.metric(
                label="🏠 BYPL", 
                value=f"{live_data['BYPL']:.0f} MW",
                delta=f"{np.random.randint(-15, 15)} MW"
            )
        
        with col4:
            st.metric(
                label="🌆 NDPL",
                value=f"{live_data['NDPL']:.0f} MW", 
                delta=f"{np.random.randint(-10, 10)} MW"
            )
        
        with col5:
            peak_status = "🔥 PEAK TIME" if live_data['is_peak_time'] else "⚡ Normal"
            st.metric(
                label="Status",
                value=peak_status,
                delta=f"Hour: {live_data['hour']:02d}:00"
            )
    
    def create_live_gauge(self, live_data):
        """Create live demand gauge"""
        
        # Determine gauge ranges based on season
        if live_data['season'] == 'Summer':
            max_capacity = 9000
            red_zone = 7500
            yellow_zone = 6500
        elif live_data['season'] == 'Winter':
            max_capacity = 5000
            red_zone = 4000
            yellow_zone = 3500
        else:
            max_capacity = 7000
            red_zone = 6000
            yellow_zone = 5000
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = live_data['DELHI'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"Delhi Power Demand - {live_data['season']} Season"},
            delta = {'reference': 5000},
            gauge = {
                'axis': {'range': [None, max_capacity]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, yellow_zone], 'color': "lightgray"},
                    {'range': [yellow_zone, red_zone], 'color': "yellow"},
                    {'range': [red_zone, max_capacity], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': red_zone
                }
            }
        ))
        
        fig.update_layout(height=400)
        return fig
    
    def create_hourly_pattern(self):
        """Create expected vs actual hourly pattern"""
        if self.data is None or self.data.empty:
            return None
        
        # Get historical hourly pattern for current month
        current_month = datetime.now().month
        historical_pattern = self.data[self.data['month'] == current_month].groupby('hour')['DELHI'].mean()
        
        # Generate simulated current day pattern
        hours = list(range(24))
        current_day_pattern = []
        
        for hour in hours:
            if hour <= datetime.now().hour:
                # Past hours - use simulated actual data
                base = historical_pattern.get(hour, 4000)
                actual = base + np.random.normal(0, 200)
                current_day_pattern.append(actual)
            else:
                # Future hours - use historical average
                current_day_pattern.append(historical_pattern.get(hour, 4000))
        
        fig = go.Figure()
        
        # Historical pattern
        fig.add_trace(go.Scatter(
            x=hours,
            y=historical_pattern.values,
            mode='lines',
            name='Historical Average',
            line=dict(color='blue', dash='dash')
        ))
        
        # Current day pattern  
        fig.add_trace(go.Scatter(
            x=hours,
            y=current_day_pattern,
            mode='lines+markers',
            name='Today',
            line=dict(color='red')
        ))
        
        # Mark current hour
        current_hour = datetime.now().hour
        fig.add_vline(
            x=current_hour,
            line_dash="dot",
            line_color="green",
            annotation_text="Current Time"
        )
        
        # Mark peak hours
        fig.add_vrect(x0=15, x1=16, fillcolor="orange", opacity=0.2, annotation_text="Afternoon Peak")
        fig.add_vrect(x0=23, x1=24, fillcolor="red", opacity=0.2, annotation_text="Night Peak")
        
        fig.update_layout(
            title="Today's Load Pattern vs Historical Average",
            xaxis_title="Hour of Day",
            yaxis_title="Demand (MW)",
            height=400
        )
        
        return fig
    
    def create_discom_breakdown(self, live_data):
        """Create distribution company breakdown"""
        
        discoms = ['BRPL', 'BYPL', 'NDPL', 'NDLS', 'MES']
        values = [live_data[discom] for discom in discoms]
        
        fig = go.Figure(data=[go.Pie(
            labels=discoms,
            values=values,
            hole=0.4,
            textinfo='label+percent+value',
            texttemplate='%{label}<br>%{value:.0f} MW<br>%{percent}'
        )])
        
        fig.update_layout(
            title="Current Load Distribution by DISCOM",
            height=400
        )
        
        return fig
    
    def create_peak_alerts(self, live_data):
        """Create peak demand alerts and predictions"""
        
        current_hour = live_data['hour']
        current_demand = live_data['DELHI']
        
        alerts = []
        
        # Current status alerts
        if live_data['is_peak_time']:
            if current_demand > 7500:
                alerts.append({
                    'type': '🚨 CRITICAL',
                    'message': f'Peak demand alert: {current_demand:.0f} MW at {current_hour:02d}:00',
                    'color': 'red'
                })
            else:
                alerts.append({
                    'type': '⚠️ WARNING', 
                    'message': f'Peak period: {current_demand:.0f} MW at {current_hour:02d}:00',
                    'color': 'orange'
                })
        
        # Upcoming peak predictions
        if current_hour == 14:  # 2 PM
            alerts.append({
                'type': '📈 FORECAST',
                'message': 'Afternoon peak expected at 15:30 - Prepare additional generation',
                'color': 'blue'
            })
        elif current_hour == 22:  # 10 PM
            alerts.append({
                'type': '📈 FORECAST',
                'message': 'Night peak expected at 23:00 - Monitor grid stability',
                'color': 'blue'
            })
        
        # Load growth alerts
        if current_demand > 6500 and live_data['season'] != 'Summer':
            alerts.append({
                'type': '📊 ANALYSIS',
                'message': f'Unusually high demand for {live_data["season"]} season',
                'color': 'purple'
            })
        
        return alerts
    
    def create_weather_impact(self):
        """Create weather impact simulation"""
        
        # Simulate current weather conditions
        current_temp = 25 + np.random.normal(0, 8)
        current_humidity = 60 + np.random.normal(0, 15)
        
        # Weather impact on demand
        temp_impact = max(0, (current_temp - 24) * 50)  # AC load
        humidity_impact = max(0, (current_humidity - 70) * 10)  # Dehumidifier load
        
        weather_data = {
            'Temperature': f"{current_temp:.1f}°C",
            'Humidity': f"{current_humidity:.0f}%",
            'Temp Impact': f"+{temp_impact:.0f} MW",
            'Humidity Impact': f"+{humidity_impact:.0f} MW"
        }
        
        return weather_data
    
    def create_comprehensive_graph(self, live_data):
        """Create comprehensive graph showing all values and trends"""
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Real-time DISCOM Breakdown', 
                'Hourly Demand Pattern',
                'Peak Hours Analysis',
                'Live vs Historical Comparison'
            ),
            specs=[[{"type": "bar"}, {"type": "scatter"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # 1. Real-time DISCOM Breakdown (Bar Chart)
        discoms = ['BRPL', 'BYPL', 'NDPL', 'NDLS', 'MES']
        discom_values = [live_data[discom] for discom in discoms]
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        
        fig.add_trace(
            go.Bar(
                x=discoms,
                y=discom_values,
                name='Current Load',
                marker_color=colors,
                text=[f"{val:.0f} MW" for val in discom_values],
                textposition='auto'
            ),
            row=1, col=1
        )
        
        # 2. Hourly Demand Pattern
        if self.data is not None and not self.data.empty:
            current_month = live_data['month']
            historical_hourly = self.data[self.data['month'] == current_month].groupby('hour')['DELHI'].mean()
            
            # Create current day pattern (simulated)
            hours = list(range(24))
            current_day = []
            for h in hours:
                if h <= live_data['hour']:
                    base = historical_hourly.get(h, 4000)
                    current_val = base + np.random.normal(0, 100)
                    if h == live_data['hour']:
                        current_val = live_data['DELHI']
                    current_day.append(current_val)
                else:
                    current_day.append(historical_hourly.get(h, 4000))
            
            fig.add_trace(
                go.Scatter(
                    x=hours,
                    y=historical_hourly.values,
                    mode='lines',
                    name='Historical Avg',
                    line=dict(color='blue', dash='dash')
                ),
                row=1, col=2
            )
            
            fig.add_trace(
                go.Scatter(
                    x=hours,
                    y=current_day,
                    mode='lines+markers',
                    name='Today',
                    line=dict(color='red'),
                    marker=dict(size=4)
                ),
                row=1, col=2
            )
        
        # 3. Peak Hours Analysis
        peak_hours = [15, 16, 23, 0, 1]
        current_peak_status = []
        peak_labels = ['15:00', '16:00', '23:00', '00:00', '01:00']
        
        for hour in peak_hours:
            if hour == live_data['hour']:
                current_peak_status.append(live_data['DELHI'])
            else:
                # Simulate expected peak values
                if live_data['season'] == 'summer':
                    expected = 7000 + np.random.normal(0, 200)
                elif live_data['season'] == 'winter':
                    expected = 3500 + np.random.normal(0, 150)
                else:
                    expected = 5000 + np.random.normal(0, 180)
                current_peak_status.append(expected)
        
        fig.add_trace(
            go.Bar(
                x=peak_labels,
                y=current_peak_status,
                name='Peak Hours',
                marker_color=['red' if h == live_data['hour'] else 'orange' for h in peak_hours],
                text=[f"{val:.0f} MW" for val in current_peak_status],
                textposition='auto'
            ),
            row=2, col=1
        )
        
        # 4. Live vs Historical Comparison (Last 7 days simulation)
        if self.data is not None and not self.data.empty:
            # Simulate last 7 days data
            dates = [datetime.now() - timedelta(days=i) for i in range(6, -1, -1)]
            historical_week = []
            current_week = []
            
            for date in dates:
                if self.data is not None and not self.data.empty:
                    day_avg = self.data[self.data['month'] == date.month]['DELHI'].mean()
                    historical_week.append(day_avg)
                    # Add some variation for "current" week
                    current_week.append(day_avg + np.random.normal(0, 200))
                else:
                    historical_week.append(4000)
                    current_week.append(4000 + np.random.normal(0, 200))
            
            fig.add_trace(
                go.Scatter(
                    x=[d.strftime('%m-%d') for d in dates],
                    y=historical_week,
                    mode='lines+markers',
                    name='Historical Week',
                    line=dict(color='blue')
                ),
                row=2, col=2
            )
            
            fig.add_trace(
                go.Scatter(
                    x=[d.strftime('%m-%d') for d in dates],
                    y=current_week,
                    mode='lines+markers',
                    name='Current Week',
                    line=dict(color='green')
                ),
                row=2, col=2
            )
        
        # Update layout
        fig.update_layout(
            height=800,
            title_text=f"Delhi Power Comprehensive Analysis - {live_data['timestamp'].strftime('%Y-%m-%d %H:%M')}",
            showlegend=True
        )
        
        # Update x-axis labels
        fig.update_xaxes(title_text="DISCOMs", row=1, col=1)
        fig.update_xaxes(title_text="Hour of Day", row=1, col=2)
        fig.update_xaxes(title_text="Peak Hours", row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=2)
        
        # Update y-axis labels
        fig.update_yaxes(title_text="Load (MW)", row=1, col=1)
        fig.update_yaxes(title_text="Demand (MW)", row=1, col=2)
        fig.update_yaxes(title_text="Peak Load (MW)", row=2, col=1)
        fig.update_yaxes(title_text="Average Load (MW)", row=2, col=2)
        
        return fig

def main():
    """Main Streamlit application"""
    
    # Title and header
    st.markdown("""
    # ⚡ Delhi Power Live Dashboard
    ### Real-time Electricity Demand Monitoring System
    """)
    
    # Initialize dashboard
    dashboard = DelhiPowerLiveDashboard()
    
    # Sidebar controls
    st.sidebar.markdown("## 🎛️ Dashboard Controls")
    
    # Auto-refresh toggle
    auto_refresh = st.sidebar.checkbox("🔄 Auto Refresh (5s)", value=True)
    
    # Manual refresh button
    if st.sidebar.button("🔄 Refresh Now"):
        st.experimental_rerun()
    
    # Display options
    st.sidebar.markdown("### 📊 Display Options")
    show_historical = st.sidebar.checkbox("📈 Show Historical Comparison", value=True)
    show_weather = st.sidebar.checkbox("🌤️ Show Weather Impact", value=True)
    show_alerts = st.sidebar.checkbox("🚨 Show Alerts", value=True)
    
    # Generate live data
    live_data = dashboard.generate_live_data()
    
    # Display current time
    st.markdown(f"**Last Updated:** {live_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Live metrics
    dashboard.create_live_metrics(live_data)
    
    # Main dashboard layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Live gauge
        gauge_fig = dashboard.create_live_gauge(live_data)
        st.plotly_chart(gauge_fig, use_container_width=True)
        
        # Hourly pattern (if enabled)
        if show_historical:
            try:
                hourly_fig = dashboard.create_hourly_pattern()
                if hourly_fig:
                    st.plotly_chart(hourly_fig, use_container_width=True)
                else:
                    st.info("Historical comparison not available - using live data only")
            except Exception as e:
                st.warning(f"Could not load historical comparison: {str(e)}")
    
    with col2:
        # DISCOM breakdown
        discom_fig = dashboard.create_discom_breakdown(live_data)
        st.plotly_chart(discom_fig, use_container_width=True)
        
        # Weather impact (if enabled)
        if show_weather:
            st.markdown("### 🌤️ Weather Impact")
            weather_data = dashboard.create_weather_impact()
            for key, value in weather_data.items():
                st.metric(key, value)
    
    # Comprehensive Analysis Graph
    st.markdown("### 📊 Comprehensive Power Analysis")
    comprehensive_fig = dashboard.create_comprehensive_graph(live_data)
    st.plotly_chart(comprehensive_fig, use_container_width=True)
    
    # Alerts section (if enabled)
    if show_alerts:
        st.markdown("### 🚨 Live Alerts & Predictions")
        alerts = dashboard.create_peak_alerts(live_data)
        
        for alert in alerts:
            if alert['color'] == 'red':
                st.error(f"{alert['type']}: {alert['message']}")
            elif alert['color'] == 'orange':
                st.warning(f"{alert['type']}: {alert['message']}")
            elif alert['color'] == 'blue':
                st.info(f"{alert['type']}: {alert['message']}")
            else:
                st.success(f"{alert['type']}: {alert['message']}")
    
    # Historical data table
    st.markdown("### 📊 Recent Historical Data")
    if dashboard.data is not None and not dashboard.data.empty:
        recent_data = dashboard.data.tail(10)[['datetime', 'DELHI', 'BRPL', 'BYPL', 'NDPL', 'NDLS', 'MES']]
        st.dataframe(recent_data, use_container_width=True)
    else:
        st.info("Historical data not available. Using simulated live data only.")
    
    # System information
    st.markdown("### ℹ️ System Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **🎯 Peak Capacity**
        - Summer: 9,000 MW
        - Winter: 5,000 MW
        - Current Season: {}
        """.format(live_data['season']))
    
    with col2:
        st.markdown("""
        **⏰ Peak Hours**
        - Afternoon: 15:30 hrs
        - Night: 23:00 hrs
        - Current: {}:00 hrs
        """.format(live_data['hour']))
    
    with col3:
        st.markdown("""
        **🏢 DISCOMs**
        - BRPL: 42% share
        - BYPL: 23% share  
        - NDPL: 28% share
        - NDLS: 5% share
        - MES: 2% share
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("**Delhi Power AI System** | Live Dashboard v1.0 | Data updates every 5 minutes")
    
    # Auto-refresh mechanism
    if auto_refresh:
        time.sleep(5)
        st.rerun()

if __name__ == "__main__":
    main()