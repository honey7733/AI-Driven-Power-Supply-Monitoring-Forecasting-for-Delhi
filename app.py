"""
Delhi Power Dashboard - Web Version for Vercel Deployment
Flask-based version that can be deployed on Vercel
"""

from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import os

app = Flask(__name__)

class DelhiPowerAPI:
    """
    API class for Delhi Power data
    """
    
    def __init__(self):
        self.load_sample_data()
    
    def load_sample_data(self):
        """Load sample data for demo"""
        try:
            # Try to load real data, fallback to simulated
            self.data = self.create_sample_data()
        except:
            self.data = self.create_sample_data()
    
    def create_sample_data(self):
        """Create sample data for demonstration"""
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='5min')
        np.random.seed(42)
        
        data = []
        for date in dates[:1000]:  # Limit for demo
            hour = date.hour
            month = date.month
            
            # Base demand based on season and hour
            if month in [6, 7, 8]:  # Summer
                base = 6000
                if hour in [15, 16]: base *= 1.3
                elif hour in [23, 0, 1]: base *= 1.25
            elif month in [12, 1, 2]:  # Winter
                base = 3000
                if hour in [15, 16, 19, 20]: base *= 1.1
            else:
                base = 4500
                if hour in [15, 16, 20, 21]: base *= 1.2
            
            total_demand = base + np.random.normal(0, 200)
            total_demand = max(total_demand, 1500)
            
            data.append({
                'datetime': date,
                'DELHI': total_demand,
                'BRPL': total_demand * 0.42,
                'BYPL': total_demand * 0.23,
                'NDPL': total_demand * 0.28,
                'NDLS': total_demand * 0.05,
                'MES': total_demand * 0.02
            })
        
        return pd.DataFrame(data)
    
    def get_live_data(self):
        """Generate current live data"""
        current_time = datetime.now()
        hour = current_time.hour
        month = current_time.month
        day_of_week = current_time.weekday()
        
        # Calculate demand based on patterns
        if month in [6, 7, 8]:  # Summer
            base_demand = 6000
            if hour in [15, 16]: peak_factor = 1.3
            elif hour in [23, 0, 1]: peak_factor = 1.25
            else: peak_factor = 1.0
        elif month in [12, 1, 2]:  # Winter
            base_demand = 3000
            peak_factor = 1.1 if hour in [15, 16, 19, 20] else 1.0
        else:
            base_demand = 4500
            peak_factor = 1.2 if hour in [15, 16, 20, 21] else 1.0
        
        weekend_factor = 0.85 if day_of_week >= 5 else 1.0
        total_demand = base_demand * peak_factor * weekend_factor + np.random.normal(0, 100)
        total_demand = max(total_demand, 1500)
        
        return {
            'timestamp': current_time.strftime('%Y-%m-%d %H:%M:%S'),
            'total_demand': round(total_demand, 2),
            'BRPL': round(total_demand * 0.42, 2),
            'BYPL': round(total_demand * 0.23, 2),
            'NDPL': round(total_demand * 0.28, 2),
            'NDLS': round(total_demand * 0.05, 2),
            'MES': round(total_demand * 0.02, 2),
            'hour': hour,
            'month': month,
            'season': 'Summer' if month in [6,7,8] else 'Winter' if month in [12,1,2] else 'Moderate',
            'is_peak': hour in [15, 16, 23, 0, 1],
            'grid_status': 'Alert' if total_demand > 7000 else 'Monitor' if total_demand > 5500 else 'Stable'
        }
    
    def get_hourly_pattern(self):
        """Get hourly demand pattern"""
        if self.data.empty:
            return {}
        
        hourly = self.data.groupby(self.data['datetime'].dt.hour)['DELHI'].mean()
        return {
            'hours': list(range(24)),
            'demand': hourly.tolist()
        }
    
    def get_discom_breakdown(self):
        """Get current DISCOM breakdown"""
        live_data = self.get_live_data()
        return {
            'labels': ['BRPL', 'BYPL', 'NDPL', 'NDLS', 'MES'],
            'values': [
                live_data['BRPL'],
                live_data['BYPL'], 
                live_data['NDPL'],
                live_data['NDLS'],
                live_data['MES']
            ]
        }

# Initialize API
delhi_api = DelhiPowerAPI()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/live')
def api_live():
    """API endpoint for live data"""
    return jsonify(delhi_api.get_live_data())

@app.route('/api/hourly')
def api_hourly():
    """API endpoint for hourly pattern"""
    return jsonify(delhi_api.get_hourly_pattern())

@app.route('/api/discom')
def api_discom():
    """API endpoint for DISCOM breakdown"""
    return jsonify(delhi_api.get_discom_breakdown())

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    if not delhi_api.data.empty:
        stats = {
            'peak_demand': float(delhi_api.data['DELHI'].max()),
            'min_demand': float(delhi_api.data['DELHI'].min()),
            'avg_demand': float(delhi_api.data['DELHI'].mean()),
            'data_points': len(delhi_api.data)
        }
    else:
        stats = {
            'peak_demand': 8631.0,
            'min_demand': 1543.0,
            'avg_demand': 4659.0,
            'data_points': 1000
        }
    
    return jsonify(stats)

# For Vercel deployment
def handler(request):
    return app(request.environ, lambda *args: None)

if __name__ == '__main__':
    app.run(debug=True)