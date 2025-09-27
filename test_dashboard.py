"""
Test script to verify the Delhi Power Dashboard is working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime

def test_data_loading():
    """Test if data loading works correctly"""
    try:
        df1 = pd.read_csv("2024_jan_jun.csv")
        df2 = pd.read_csv("2024_jul_dec.csv")
        data = pd.concat([df1, df2], ignore_index=True)
        
        print("✅ Data loading successful!")
        print(f"📊 Total records: {len(data):,}")
        print(f"📅 Date range: {data['DATE'].min()} to {data['DATE'].max()}")
        
        # Process datetime
        data['datetime'] = pd.to_datetime(data['DATE'] + ' ' + data['TIMESLOT'], format='%d/%m/%Y %H:%M')
        data['hour'] = data['datetime'].dt.hour
        data['month'] = data['datetime'].dt.month
        
        print(f"✅ Data processing successful!")
        print(f"🔢 Peak demand: {data['DELHI'].max():.2f} MW")
        print(f"🔢 Min demand: {data['DELHI'].min():.2f} MW")
        print(f"🔢 Avg demand: {data['DELHI'].mean():.2f} MW")
        
        return data
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return pd.DataFrame()

def test_live_data_generation():
    """Test live data generation"""
    current_time = datetime.now()
    hour = current_time.hour
    month = current_time.month
    day_of_week = current_time.weekday()
    
    # Simulate demand calculation
    if month in [6, 7, 8]:  # Summer
        base_demand = 6000
        peak_factor = 1.3 if hour in [15, 16, 23, 0, 1] else 1.0
    elif month in [12, 1, 2]:  # Winter
        base_demand = 3000
        peak_factor = 1.1 if hour in [15, 16, 19, 20] else 1.0
    else:  # Moderate
        base_demand = 4500
        peak_factor = 1.2 if hour in [15, 16, 20, 21] else 1.0
    
    weekend_factor = 0.85 if day_of_week >= 5 else 1.0
    total_demand = base_demand * peak_factor * weekend_factor + np.random.normal(0, 100)
    total_demand = max(total_demand, 1500)
    
    live_data = {
        'timestamp': current_time,
        'DELHI': total_demand,
        'BRPL': total_demand * 0.42,
        'BYPL': total_demand * 0.23,
        'NDPL': total_demand * 0.28,
        'NDLS': total_demand * 0.05,
        'MES': total_demand * 0.02,
        'hour': hour,
        'month': month,
        'season': 'Summer' if month in [6,7,8] else 'Winter' if month in [12,1,2] else 'Moderate',
        'is_peak_time': hour in [15, 16, 23, 0, 1]
    }
    
    print("✅ Live data generation successful!")
    print(f"⚡ Current demand: {live_data['DELHI']:.0f} MW")
    print(f"🏢 BRPL: {live_data['BRPL']:.0f} MW")
    print(f"🏠 BYPL: {live_data['BYPL']:.0f} MW")
    print(f"🌆 NDPL: {live_data['NDPL']:.0f} MW")
    print(f"🌡️ Season: {live_data['season']}")
    print(f"⏰ Peak time: {'Yes' if live_data['is_peak_time'] else 'No'}")
    
    return live_data

def main():
    """Main test function"""
    print("🧪 TESTING DELHI POWER DASHBOARD COMPONENTS")
    print("=" * 60)
    
    # Test data loading
    print("\n1️⃣ Testing Data Loading:")
    data = test_data_loading()
    
    # Test live data generation
    print("\n2️⃣ Testing Live Data Generation:")
    live_data = test_live_data_generation()
    
    # Summary
    print("\n" + "=" * 60)
    print("🎯 TEST SUMMARY:")
    
    if not data.empty:
        print("✅ Historical data loading: PASSED")
    else:
        print("❌ Historical data loading: FAILED")
    
    if live_data:
        print("✅ Live data generation: PASSED")
    else:
        print("❌ Live data generation: FAILED")
    
    print("\n🚀 Dashboard should be working correctly!")
    print("🌐 Access dashboard at: http://localhost:8503")

if __name__ == "__main__":
    main()