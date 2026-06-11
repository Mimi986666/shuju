import pandas as pd
import numpy as np

CHINESE_HOLIDAYS = [
    (1, 1),    # 元旦
    (1, 2),    # 元旦
    (1, 3),    # 元旦
    (4, 4),    # 清明节
    (4, 5),    # 清明节
    (4, 6),    # 清明节
    (5, 1),    # 劳动节
    (5, 2),    # 劳动节
    (5, 3),    # 劳动节
    (6, 22),   # 端午节
    (6, 23),   # 端午节
    (6, 24),   # 端午节
    (9, 15),   # 中秋节
    (9, 16),   # 中秋节
    (9, 17),   # 中秋节
    (10, 1),   # 国庆节
    (10, 2),   # 国庆节
    (10, 3),   # 国庆节
    (10, 4),   # 国庆节
    (10, 5),   # 国庆节
    (10, 6),   # 国庆节
    (10, 7),   # 国庆节
    (12, 31),  # 年末
]

def load_data(filepath='data/mock_consumption.csv'):
    try:
        df = pd.read_csv(filepath, encoding='utf-8-sig')
        df['消费时间'] = pd.to_datetime(df['消费时间'])
        return df
    except FileNotFoundError:
        return None

def filter_by_month(df, year, month):
    filtered = df[(df['消费时间'].dt.year == year) & (df['消费时间'].dt.month == month)]
    return filtered

def is_holiday(date):
    month_day = (date.month, date.day)
    return month_day in CHINESE_HOLIDAYS

def filter_school_days(df):
    df['is_holiday'] = df['消费时间'].apply(lambda x: is_holiday(x.date()))
    df['is_weekend'] = df['消费时间'].dt.weekday >= 5
    
    filtered = df[(~df['is_holiday']) | df['消费地点'].str.contains('校内|宿舍|食堂')]
    return filtered

def calculate_daily_average(df):
    daily_totals = df.groupby(df['消费时间'].dt.date)['消费金额'].sum()
    return round(daily_totals.mean(), 2)

def calculate_category_ratio(df):
    category_totals = df.groupby('消费类型')['消费金额'].sum()
    total = category_totals.sum()
    ratio = (category_totals / total * 100).round(2)
    return ratio.sort_values(ascending=False)

def calculate_weekday_weekend_diff(df):
    df['is_weekend'] = df['消费时间'].dt.weekday >= 5
    weekday_avg = df[~df['is_weekend']].groupby(df[~df['is_weekend']]['消费时间'].dt.date)['消费金额'].sum().mean()
    weekend_avg = df[df['is_weekend']].groupby(df[df['is_weekend']]['消费时间'].dt.date)['消费金额'].sum().mean()
    return round(weekday_avg, 2), round(weekend_avg, 2), round(weekend_avg - weekday_avg, 2)

def calculate_time_segment(df):
    def get_segment(hour):
        if 6 <= hour < 12:
            return '上午'
        elif 12 <= hour < 18:
            return '下午'
        elif 18 <= hour < 24:
            return '晚上'
        else:
            return '凌晨'
    
    df['时段'] = df['消费时间'].dt.hour.apply(get_segment)
    segment_totals = df.groupby('时段')['消费金额'].sum()
    return segment_totals

def calculate_weekly_data(df):
    df['周'] = df['消费时间'].dt.isocalendar().week
    weekly_totals = df.groupby('周')['消费金额'].sum().round(2)
    return weekly_totals

def calculate_monthly_trend(df):
    df['日期'] = df['消费时间'].dt.date
    daily_totals = df.groupby('日期')['消费金额'].sum()
    return daily_totals

def calculate_monthly_total(df):
    return round(df['消费金额'].sum(), 2)

def detect_overbudget(total_spent, budget):
    if budget <= 0:
        return False, 0
    return total_spent > budget, round(total_spent - budget, 2)