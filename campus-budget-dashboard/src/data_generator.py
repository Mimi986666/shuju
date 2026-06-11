import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# ========== 【改动】重新定义7个消费大类及其细分项 ===========
CONSUMPTION_CATEGORIES = {
    '餐饮开销': ['食堂就餐', '外卖点餐', '校外餐饮'],
    '基础刚需': ['水电费', '日用品', '交通出行'],
    '学习支出': ['书籍资料', '文具用品', '打印复印', '课程培训'],
    '个人消费': ['护肤品', '服装鞋帽', '电子产品'],
    '娱乐消遣': ['电影演出', '游戏充值', '运动健身'],
    '社交花费': ['聚餐聚会', '礼物礼品', '通讯费用'],
    '杂项备用': ['快递邮寄', '维修服务', '其他支出']
}

# ========== 【改动】消费大类权重配置 ===========
CATEGORY_WEIGHTS = {
    '餐饮开销': 0.35,
    '基础刚需': 0.20,
    '学习支出': 0.10,
    '个人消费': 0.15,
    '娱乐消遣': 0.08,
    '社交花费': 0.07,
    '杂项备用': 0.05
}

# ========== 【改动】细分项金额范围配置 ===========
ITEM_AMOUNT_RANGES = {
    '食堂就餐': (6, 22),
    '外卖点餐': (18, 45),
    '校外餐饮': (30, 80),
    '水电费': (80, 180),
    '日用品': (10, 60),
    '交通出行': (2, 20),
    '书籍资料': (20, 100),
    '文具用品': (5, 30),
    '打印复印': (1, 15),
    '课程培训': (50, 300),
    '护肤品': (30, 150),
    '服装鞋帽': (50, 300),
    '电子产品': (100, 1000),
    '电影演出': (30, 100),
    '游戏充值': (10, 100),
    '运动健身': (20, 80),
    '聚餐聚会': (50, 200),
    '礼物礼品': (20, 150),
    '通讯费用': (30, 100),
    '快递邮寄': (5, 30),
    '维修服务': (10, 100),
    '其他支出': (5, 50)
}

# ========== 【改动】消费地点配置 ===========
ITEM_LOCATIONS = {
    '食堂就餐': ['一食堂', '二食堂', '三食堂', '教工餐厅'],
    '外卖点餐': ['美团外卖', '饿了么', '校园外卖'],
    '校外餐饮': ['校外餐馆', '商圈餐厅', '快餐店'],
    '水电费': ['宿舍缴费', '校园卡充值'],
    '日用品': ['校内超市', '便利店', '小卖部'],
    '交通出行': ['公交地铁', '共享单车', '打车出行'],
    '书籍资料': ['书店', '网购书籍', '二手书市'],
    '文具用品': ['文具店', '校内超市', '网购文具'],
    '打印复印': ['打印店', '图书馆打印', '自助打印'],
    '课程培训': ['培训机构', '网课平台', '校内讲座'],
    '护肤品': ['化妆品店', '网购护肤', '超市专柜'],
    '服装鞋帽': ['服装店', '网购服装', '商场购物'],
    '电子产品': ['数码店', '网购电子', '校园维修'],
    '电影演出': ['电影院', '演出场馆', '线上观影'],
    '游戏充值': ['游戏平台', 'Steam', '手机游戏'],
    '运动健身': ['健身房', '球场', '运动器材'],
    '聚餐聚会': ['餐厅聚会', 'KTV', '酒吧茶馆'],
    '礼物礼品': ['礼品店', '网购礼品', '手工制作'],
    '通讯费用': ['话费充值', '流量包', '宽带费'],
    '快递邮寄': ['快递点', '邮局', '校园快递'],
    '维修服务': ['维修店', '校园维修', '上门服务'],
    '其他支出': ['杂项支出', '临时支出', '备用支出']
}

# ========== 【保持】时段配置不变 ===========
TIME_RANGES = {
    '早餐': (7, 10),
    '午餐': (11, 14),
    '晚餐': (17, 21),
    '其他': (0, 24)
}

TIME_WEIGHTS = [0.20, 0.35, 0.30, 0.15]

# ========== 【改动】餐饮时段配置 ===========
MEAL_TIME_WINDOWS = [
    {'name': '早餐', 'start': 7, 'end': 9},
    {'name': '午餐', 'start': 11, 'end': 13},
    {'name': '晚餐', 'start': 17, 'end': 19}
]

def generate_month_data(year, month, target_total, multiplier=1.0):
    """
    生成单月消费数据
    【改动】添加消费大类和细分项字段
    """
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(days=1)
    
    days_in_month = (end_date - start_date).days + 1
    data = []
    
    # ========== 【改动】水电费每月仅生成1条 ===========
    utilities_day = random.randint(1, days_in_month)
    utilities_date = start_date + timedelta(days=utilities_day - 1)
    utilities_hour = random.randint(9, 18)
    utilities_time = utilities_date.replace(hour=utilities_hour, minute=random.randint(0, 59), second=random.randint(0, 59))
    utilities_amount = round(random.uniform(ITEM_AMOUNT_RANGES['水电费'][0], ITEM_AMOUNT_RANGES['水电费'][1]), 2)
    data.append({
        '消费时间': utilities_time.strftime('%Y-%m-%d %H:%M:%S'),
        '消费大类': '基础刚需',
        '消费类型': '水电费',
        '消费金额': utilities_amount,
        '消费地点': random.choice(ITEM_LOCATIONS['水电费'])
    })
    
    for day_offset in range(days_in_month):
        current_date = start_date + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5
        
        # ========== 【改动】调整每日消费条数 ===========
        base_records = random.randint(2, 4) if is_weekend else random.randint(3, 5)
        num_records = int(base_records * multiplier)
        
        # ========== 【改动】餐饮条数限制 ===========
        max_meal_records = 7
        meal_records_today = 0
        meal_times_today = []
        
        for _ in range(num_records):
            # ========== 【改动】消费大类选择 ===========
            category = random.choices(list(CATEGORY_WEIGHTS.keys()), weights=list(CATEGORY_WEIGHTS.values()))[0]
            
            # 排除已生成水电费的基础刚需
            if category == '基础刚需':
                available_items = ['日用品', '交通出行']
            else:
                available_items = CONSUMPTION_CATEGORIES[category]
            
            item = random.choice(available_items)
            
            # ========== 【改动】餐饮条数和时间间隔限制 ===========
            if item in ['食堂就餐', '外卖点餐', '校外餐饮']:
                if meal_records_today >= max_meal_records:
                    # 已达上限，改为其他类型
                    category = random.choice(['学习支出', '个人消费', '娱乐消遣', '杂项备用'])
                    item = random.choice(CONSUMPTION_CATEGORIES[category])
            
            if item in ['食堂就餐', '外卖点餐', '校外餐饮']:
                time_window = random.choice(MEAL_TIME_WINDOWS)
                hour = random.randint(time_window['start'], time_window['end'] - 1)
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                
                consumption_time = current_date.replace(hour=hour, minute=minute, second=second)
                
                # 检查时间间隔
                valid_time = True
                for prev_time in meal_times_today:
                    time_diff = abs((consumption_time - prev_time).total_seconds() / 3600)
                    if time_diff < 2:
                        valid_time = False
                        break
                
                if not valid_time:
                    for alt_window in MEAL_TIME_WINDOWS:
                        alt_hour = random.randint(alt_window['start'], alt_window['end'] - 1)
                        alt_time = current_date.replace(hour=alt_hour, minute=random.randint(0, 59), second=random.randint(0, 59))
                        
                        alt_valid = True
                        for prev_time in meal_times_today:
                            time_diff = abs((alt_time - prev_time).total_seconds() / 3600)
                            if time_diff < 2:
                                alt_valid = False
                                break
                        
                        if alt_valid:
                            consumption_time = alt_time
                            valid_time = True
                            break
                
                if not valid_time:
                    category = random.choice(['学习支出', '个人消费', '杂项备用'])
                    item = random.choice(CONSUMPTION_CATEGORIES[category])
                else:
                    meal_times_today.append(consumption_time)
                    meal_records_today += 1
            
            # ========== 【保持】其他消费类型时间生成 ===========
            if item not in ['食堂就餐', '外卖点餐', '校外餐饮']:
                time_period = random.choices(list(TIME_RANGES.keys()), weights=TIME_WEIGHTS)[0]
                if time_period == '其他':
                    hour = random.randint(0, 23)
                else:
                    start_h, end_h = TIME_RANGES[time_period]
                    hour = random.randint(start_h, end_h - 1)
                
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                consumption_time = current_date.replace(hour=hour, minute=minute, second=second)
            
            # ========== 【改动】金额生成逻辑 ===========
            min_amount, max_amount = ITEM_AMOUNT_RANGES[item]
            
            if item == '食堂就餐':
                amount = random.randint(int(min_amount), int(max_amount))
            else:
                amount = round(random.uniform(min_amount, max_amount), 2)
            
            location = random.choice(ITEM_LOCATIONS[item])
            
            data.append({
                '消费时间': consumption_time.strftime('%Y-%m-%d %H:%M:%S'),
                '消费大类': category,
                '消费类型': item,
                '消费金额': amount,
                '消费地点': location
            })
    
    return data

def generate_consumption_data(days=90):
    """
    生成90天消费数据（保持原有逻辑）
    【保持】数据总量、月份筛选、预算超支预警不变
    """
    end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=days)
    
    data = []
    
    current_date = start_date
    # ========== 【保持】月份配置不变 ===========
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
    """保存数据到CSV文件"""
    df.to_csv(filepath, index=False, encoding='utf-8-sig')

if __name__ == '__main__':
    df = generate_consumption_data()
    save_to_csv(df)
    print(f"Generated {len(df)} records")
    print(f"Total amount: {df['消费金额'].sum():.2f}")
    
    # ========== 【改动】验证新分类统计 ===========
    print("\n消费大类统计：")
    category_stats = df.groupby('消费大类')['消费金额'].sum()
    for cat, total in category_stats.items():
        print(f"{cat}: {total:.2f}")
    
    df['月份'] = df['消费时间'].dt.to_period('M')
    monthly = df.groupby('月份')['消费金额'].sum()
    print("\n月度消费统计：")
    for month, total in monthly.items():
        print(f"{month}: {total:.2f}")