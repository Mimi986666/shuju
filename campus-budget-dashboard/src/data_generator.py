import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

CONSUMPTION_TYPES = ['就餐', '超市', '外卖', '网购', '水电费']
CONSUMPTION_TYPE_WEIGHTS = [0.50, 0.20, 0.15, 0.10, 0.05]

LOCATION_MAP = {
    '就餐': ['一食堂', '二食堂', '三食堂', '教工餐厅'],
    '超市': ['校内超市', '便利店', '小卖部'],
    '外卖': ['外卖配送', '校外餐馆'],
    '网购': ['淘宝', '京东', '拼多多', '其他平台'],
    '水电费': ['宿舍缴费', '校园卡充值']
}

AMOUNT_RANGES = {
    '就餐': (6, 22),
    '超市': (10, 60),
    '外卖': (18, 35),
    '网购': (50, 180),
    '水电费': (80, 180)
}

TIME_RANGES = {
    '早餐': (7, 10),
    '午餐': (11, 14),
    '晚餐': (17, 21),
    '其他': (0, 24)
}

TIME_WEIGHTS = [0.20, 0.35, 0.30, 0.15]

def generate_month_data(year, month, target_total, multiplier=1.0):
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(days=1)
    
    days_in_month = (end_date - start_date).days + 1
    data = []
    
    target_per_day = target_total / days_in_month
    
    for day_offset in range(days_in_month):
        current_date = start_date + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5
        
        base_records = random.randint(3, 5) if is_weekend else random.randint(4, 6)
        num_records = int(base_records * multiplier)
        
        for _ in range(num_records):
            cons_type = random.choices(CONSUMPTION_TYPES, weights=CONSUMPTION_TYPE_WEIGHTS)[0]
            
            time_period = random.choices(list(TIME_RANGES.keys()), weights=TIME_WEIGHTS)[0]
            if time_period == '其他':
                hour = random.randint(0, 23)
            else:
                start_h, end_h = TIME_RANGES[time_period]
                hour = random.randint(start_h, end_h - 1)
            
            minute = random.randint(0, 59)
            second = random.randint(0, 59)
            
            consumption_time = current_date.replace(hour=hour, minute=minute, second=second)
            
            min_amount, max_amount = AMOUNT_RANGES[cons_type]
            
            if cons_type == '就餐':
                amount = random.randint(int(min_amount), int(max_amount))
            else:
                amount = round(random.uniform(min_amount, max_amount), 2)
            
            location = random.choice(LOCATION_MAP[cons_type])
            
            data.append({
                '消费时间': consumption_time.strftime('%Y-%m-%d %H:%M:%S'),
                '消费类型': cons_type,
                '消费金额': amount,
                '消费地点': location
            })
    
    return data

def generate_consumption_data(days=90):
    end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=days)
    
    data = []
    
    current_date = start_date
    month_configs = [
        {'budget': 1500, 'multiplier': 0.85, 'over': False},
        {'budget': 2000, 'multiplier': 1.3, 'over': True},
        {'budget': 1800, 'multiplier': 1.0, 'over': False}
    ]
    
    config_idx = 0
    current_year = start_date.year
    current_month = start_date.month
    
    while current_date <= end_date:
        if current_date.day == 1 or current_date == start_date:
            config = month_configs[config_idx % len(month_configs)]
            config_idx += 1
        
        if current_date.month == current_month:
            month_data = generate_month_data(
                current_date.year, 
                current_date.month, 
                config['budget'],
                config['multiplier']
            )
            data.extend(month_data)
            current_month = current_date.month + 1 if current_date.month < 12 else 1
            current_year = current_date.year if current_date.month < 12 else current_date.year + 1
            current_date = datetime(current_year, current_month, 1)
        else:
            current_date = current_date + timedelta(days=1)
    
    df = pd.DataFrame(data)
    df['消费时间'] = pd.to_datetime(df['消费时间'])
    df = df[df['消费时间'] <= end_date]
    df = df[df['消费时间'] >= start_date]
    
    return df

def save_to_csv(df, filepath='data/mock_consumption.csv'):
    df.to_csv(filepath, index=False, encoding='utf-8-sig')

if __name__ == '__main__':
    df = generate_consumption_data()
    save_to_csv(df)
    print(f"Generated {len(df)} records")
    print(f"Total amount: {df['消费金额'].sum():.2f}")
    
    df['月份'] = df['消费时间'].dt.to_period('M')
    monthly = df.groupby('月份')['消费金额'].sum()
    print("\n月度消费统计：")
    for month, total in monthly.items():
        print(f"{month}: ¥{total:.2f}")