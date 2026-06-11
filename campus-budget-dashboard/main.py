import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

from src.data_generator import generate_consumption_data, save_to_csv
from src.data_processor import (
    filter_by_month, filter_school_days,
    calculate_daily_average, calculate_category_ratio,
    calculate_weekday_weekend_diff, calculate_time_segment,
    calculate_weekly_data, calculate_monthly_trend,
    calculate_monthly_total, detect_overbudget
)
from src.database import init_database, add_consumption, load_from_database, save_to_database

CONSUMPTION_TYPES = ['就餐', '超市', '外卖', '网购', '水电费']

LOCATION_MAP = {
    '就餐': ['一食堂', '二食堂', '三食堂', '教工餐厅'],
    '超市': ['校内超市', '便利店', '小卖部'],
    '外卖': ['外卖配送', '校外餐馆'],
    '网购': ['淘宝', '京东', '拼多多', '其他平台'],
    '水电费': ['宿舍缴费', '校园卡充值']
}

TIME_SEGMENT_COLORS = {
    '凌晨': '#3B528B',
    '上午': '#3D9970',
    '下午': '#E6A06D',
    '晚上': '#B85450'
}

def initialize_data():
    init_database()
    df = load_from_database()
    if df is None or len(df) == 0:
        df = generate_consumption_data(days=90)
        save_to_database(df)
        save_to_csv(df)
    return df

def main():
    st.set_page_config(page_title='校园消费账单看板', layout='wide')
    
    st.title('📊 大学生校园消费账单可视化看板')
    
    df = initialize_data()
    
    months = df['消费时间'].dt.to_period('M').unique()
    months = sorted(months, reverse=True)
    month_options = [f"{m.year}年{m.month}月" for m in months]
    
    with st.sidebar:
        st.header('⚙️ 筛选条件')
        
        selected_month = st.selectbox('📅 选择月份', month_options, index=0)
        
        selected_types = st.multiselect(
            '🏷️ 消费类型',
            CONSUMPTION_TYPES,
            default=CONSUMPTION_TYPES,
            help='选择要显示的消费类型'
        )
        
        budget = st.number_input('💰 月度预算（元）', min_value=0, max_value=10000, value=2000, step=100)
    
    selected_year = int(selected_month.split('年')[0])
    selected_month_num = int(selected_month.split('年')[1].replace('月', ''))
    
    st.header('✏️ 新增消费记录')
    record_col1, record_col2, record_col3, record_col4, record_col5 = st.columns([1, 1, 1, 1, 0.5])
    
    with record_col1:
        record_type = st.selectbox('消费类型', CONSUMPTION_TYPES, key='record_type')
    
    with record_col2:
        record_location = st.selectbox('消费地点', LOCATION_MAP[record_type], key='record_location')
    
    with record_col3:
        record_amount = st.number_input('消费金额', min_value=0.01, max_value=1000.0, value=15.0, step=0.01, key='record_amount')
    
    with record_col4:
        record_date = st.date_input('消费日期', datetime.now(), key='record_date')
    
    with record_col5:
        record_time = st.time_input('消费时间', datetime.now().time(), key='record_time')
        if st.button('📝 添加', key='add_record'):
            consume_time = datetime.combine(record_date, record_time).strftime('%Y-%m-%d %H:%M:%S')
            add_consumption(consume_time, record_type, record_amount, record_location)
            st.success('✅ 添加成功！')
            st.rerun()
    
    st.markdown('---')
    
    filtered_df = filter_by_month(df, selected_year, selected_month_num)
    filtered_df = filter_school_days(filtered_df)
    
    if selected_types:
        filtered_df = filtered_df[filtered_df['消费类型'].isin(selected_types)]
    
    monthly_total = calculate_monthly_total(filtered_df)
    daily_avg = calculate_daily_average(filtered_df)
    weekday_avg, weekend_avg, diff = calculate_weekday_weekend_diff(filtered_df)
    category_ratio = calculate_category_ratio(filtered_df)
    weekly_data = calculate_weekly_data(filtered_df)
    monthly_trend = calculate_monthly_trend(filtered_df)
    time_segment = calculate_time_segment(filtered_df)
    
    overbudget, over_amount = detect_overbudget(monthly_total, budget)
    
    if overbudget:
        st.error(f"⚠️ 超支预警！本月已消费 ¥{monthly_total}，超出预算 ¥{over_amount}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric('本月总消费', f'¥{monthly_total}')
    with col2:
        st.metric('日均消费', f'¥{daily_avg}')
    with col3:
        st.metric('工作日日均', f'¥{weekday_avg}')
    with col4:
        st.metric('周末日均', f'¥{weekend_avg}')
    
    st.markdown('---')
    
    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.subheader('📈 月度支出趋势')
        if not monthly_trend.empty:
            fig_trend = px.line(
                x=monthly_trend.index,
                y=monthly_trend.values,
                labels={'x': '日期', 'y': '消费金额(元)'},
                title='每日消费趋势',
                template='plotly_white'
            )
            avg_daily = budget / 30 if budget > 0 else 0
            fig_trend.add_hline(y=avg_daily, line_dash='dash', line_color='red', annotation_text='日均预算线')
            st.plotly_chart(fig_trend, width='stretch')
        else:
            st.warning('该月暂无数据')
    
    with row1_col2:
        st.subheader('🥧 品类消费占比')
        if not category_ratio.empty:
            fig_pie = px.pie(
                values=category_ratio.values,
                names=category_ratio.index,
                hole=0.3,
                title='消费类型分布',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig_pie, width='stretch')
        else:
            st.warning('该月暂无数据')
    
    st.markdown('---')
    
    row2_col1, row2_col2 = st.columns(2)
    
    with row2_col1:
        st.subheader('📊 每周消费对比')
        if not weekly_data.empty:
            fig_bar = go.Figure(data=[go.Bar(
                x=[f'第{int(w)}周' for w in weekly_data.index],
                y=weekly_data.values,
                text=[f'¥{v:.0f}' for v in weekly_data.values],
                textposition='auto',
                marker_color=px.colors.sequential.Blues[:len(weekly_data)]
            )])
            fig_bar.update_layout(
                title='每周消费金额',
                xaxis_title='周',
                yaxis_title='消费金额(元)',
                template='plotly_white'
            )
            st.plotly_chart(fig_bar, width='stretch')
        else:
            st.warning('该月暂无数据')
    
    with row2_col2:
        st.subheader('⏰ 时段消费高峰')
        if not time_segment.empty:
            segment_order = ['凌晨', '上午', '下午', '晚上']
            time_segment = time_segment.reindex(segment_order)
            
            max_y = max(time_segment.values) * 1.15
            
            fig_segment = go.Figure(data=[go.Bar(
                x=time_segment.index,
                y=time_segment.values,
                text=[f'¥{round(v, 2)}' for v in time_segment.values],
                textposition='auto',
                marker_color=[TIME_SEGMENT_COLORS[s] for s in time_segment.index]
            )])
            fig_segment.update_layout(
                title='各时段消费金额',
                xaxis_title='时段',
                yaxis_title='消费金额(元)',
                yaxis_range=[0, max_y],
                template='plotly_white'
            )
            st.plotly_chart(fig_segment, width='stretch')
        else:
            st.warning('该月暂无数据')
    
    st.markdown('---')
    
    st.subheader('📋 消费明细')
    
    detail_types = st.multiselect(
        '筛选消费类型',
        CONSUMPTION_TYPES,
        default=CONSUMPTION_TYPES,
        key='detail_types'
    )
    
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        date_min = filtered_df['消费时间'].min().date() if not filtered_df.empty else datetime.now().date()
        date_max = filtered_df['消费时间'].max().date() if not filtered_df.empty else datetime.now().date()
        detail_start = st.date_input('开始日期', date_min, key='detail_start')
    with col2:
        detail_end = st.date_input('结束日期', date_max, key='detail_end')
    with col3:
        amount_range = st.slider('金额范围(元)', 0, 500, (0, 500), key='amount_slider')
    
    if st.button('🔄 重置筛选', key='reset_filter'):
        st.rerun()
    
    detail_df = filtered_df[
        (filtered_df['消费类型'].isin(detail_types)) &
        (filtered_df['消费时间'] >= pd.to_datetime(detail_start)) &
        (filtered_df['消费时间'] <= pd.to_datetime(detail_end) + timedelta(days=1)) &
        (filtered_df['消费金额'] >= amount_range[0]) &
        (filtered_df['消费金额'] <= amount_range[1])
    ]
    
    detail_df = detail_df[['消费时间', '消费类型', '消费金额', '消费地点']].sort_values('消费时间', ascending=False)
    detail_df['消费时间'] = detail_df['消费时间'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    st.dataframe(detail_df, use_container_width=True, hide_index=True)

if __name__ == '__main__':
    main()