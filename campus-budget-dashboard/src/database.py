import sqlite3
import pandas as pd
from datetime import datetime

DB_PATH = 'data/consumption.db'

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # ========== 【改动】添加消费大类字段 ===========
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS consumption (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            consume_time TEXT NOT NULL,
            consume_category TEXT NOT NULL,
            consume_type TEXT NOT NULL,
            amount REAL NOT NULL,
            location TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# ========== 【改动】添加消费大类参数 ===========
def add_consumption(consume_time, consume_category, consume_type, amount, location):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO consumption (consume_time, consume_category, consume_type, amount, location)
        VALUES (?, ?, ?, ?, ?)
    ''', (consume_time, consume_category, consume_type, amount, location))
    
    conn.commit()
    conn.close()
    return cursor.lastrowid

def get_all_consumption():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql('SELECT * FROM consumption', conn)
    conn.close()
    
    if not df.empty:
        df['consume_time'] = pd.to_datetime(df['consume_time'])
        df['created_at'] = pd.to_datetime(df['created_at'])
    return df

# ========== 【改动】加载时包含消费大类字段 ===========
def load_from_database():
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql('SELECT consume_time, consume_category, consume_type, amount, location FROM consumption', conn)
        conn.close()
        
        if not df.empty:
            df.columns = ['消费时间', '消费大类', '消费类型', '消费金额', '消费地点']
            df['消费时间'] = pd.to_datetime(df['消费时间'])
            return df
        return None
    except:
        conn.close()
        return None

# ========== 【改动】保存时包含消费大类字段 ===========
def save_to_database(df):
    conn = sqlite3.connect(DB_PATH)
    temp_df = df.copy()
    temp_df.columns = ['consume_time', 'consume_category', 'consume_type', 'amount', 'location']
    temp_df['consume_time'] = temp_df['consume_time'].astype(str)
    temp_df.to_sql('consumption', conn, if_exists='append', index=False)
    conn.close()

# ========== 【改动】按月查询时包含消费大类字段 ===========
def get_consumption_by_month(year, month):
    conn = sqlite3.connect(DB_PATH)
    query = '''
        SELECT consume_time, consume_category, consume_type, amount, location
        FROM consumption
        WHERE strftime('%Y', consume_time) = ? AND strftime('%m', consume_time) = ?
    '''
    df = pd.read_sql(query, conn, params=(str(year), f'{month:02d}'))
    conn.close()
    
    if not df.empty:
        df.columns = ['消费时间', '消费大类', '消费类型', '消费金额', '消费地点']
        df['消费时间'] = pd.to_datetime(df['消费时间'])
    return df