import dash
from dash import dcc, html, Input, Output, State, callback, ClientsideFunction, MATCH, ALL
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime
import time

# 初始化Dash应用，添加自定义样式
app = dash.Dash(__name__,
                external_stylesheets=[
                    dbc.themes.BOOTSTRAP,
                    dbc.icons.BOOTSTRAP,
                    # 可以添加额外的CSS库
                    'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css'
                ],
                meta_tags=[
                    {'name': 'viewport', 'content': 'width=device-width, initial-scale=1.0'}
                ])
app.title = "物流追溯系统数据分析平台"

# 添加自定义CSS
app.config.external_stylesheets.append({
    'href': '/assets/custom.css',
    'rel': 'stylesheet'
})

# 设置API基础URL
API_BASE_URL = "http://localhost:5001/api"

# 自定义CSS样式
custom_css = '''
/* 自定义全局样式 */
:root {
    --primary-color: #165DFF;
    --secondary-color: #00B42A;
    --warning-color: #FF7D00;
    --danger-color: #F53F3F;
    --dark-color: #1D2129;
    --light-color: #F2F3F5;
    --border-radius: 8px;
    --shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    --transition: all 0.3s ease;
}

/* 自定义容器样式 */
.dashboard-container {
    min-height: 100vh;
    background-color: #FAFAFA;
}

/* 自定义卡片样式 */
.custom-card {
    border-radius: var(--border-radius);
    box-shadow: var(--shadow);
    transition: var(--transition);
    margin-bottom: 24px;
}

.custom-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
}

.card-header {
    background-color: white !important;
    font-weight: 600;
    color: var(--dark-color);
    border-bottom: 1px solid #E5E6EB;
}

/* 自定义按钮样式 */
.custom-button {
    border-radius: var(--border-radius);
    transition: var(--transition);
    font-weight: 500;
    padding: 8px 16px;
    border: none;
}

.custom-button:hover {
    transform: translateY(-1px);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* 自定义标签页样式 */
.nav-tabs {
    border-bottom: 2px solid #F2F3F5;
    margin-bottom: 20px;
}

.nav-tabs .nav-item .nav-link {
    border-radius: var(--border-radius) var(--border-radius) 0 0;
    padding: 10px 20px;
    font-weight: 500;
    color: #86909C;
    transition: var(--transition);
}

.nav-tabs .nav-item .nav-link.active {
    color: var(--primary-color);
    background-color: white;
    border-color: var(--primary-color) var(--primary-color) transparent;
    box-shadow: 0 -2px 0 0 var(--primary-color) inset;
}

/* 自定义表格样式 */
.custom-table {
    border-radius: var(--border-radius);
    overflow: hidden;
}

/* 自定义输入框样式 */
.custom-input {
    border-radius: var(--border-radius);
    border: 1px solid #DCDFE6;
    transition: var(--transition);
}

.custom-input:focus {
    border-color: var(--primary-color);
    box-shadow: 0 0 0 2px rgba(22, 93, 255, 0.2);
}

/* 自定义加载动画 */
.loading-spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid #f3f3f3;
    border-top: 3px solid var(--primary-color);
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* 数据可视化图表样式 */
.graph-container {
    width: 100%;
    height: 100%;
    min-height: 300px;
}

/* 响应式设计 */
@media (max-width: 768px) {
    .dashboard-header {
        padding: 16px !important;
    }

    .nav-tabs .nav-item .nav-link {
        padding: 8px 12px;
        font-size: 14px;
    }

    .custom-card {
        margin-bottom: 16px;
    }
}

/* 工具提示样式 */
.tooltip {
    position: relative;
    display: inline-block;
}

.tooltip .tooltiptext {
    visibility: hidden;
    width: 200px;
    background-color: var(--dark-color);
    color: white;
    text-align: center;
    border-radius: 6px;
    padding: 8px;
    position: absolute;
    z-index: 1;
    bottom: 125%;
    left: 50%;
    margin-left: -100px;
    opacity: 0;
    transition: opacity 0.3s;
}

.tooltip:hover .tooltiptext {
    visibility: visible;
    opacity: 1;
}

/* 状态指示器样式 */
.status-indicator {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 6px;
}

.status-delivered { background-color: var(--secondary-color); }
.status-in_transit { background-color: var(--primary-color); }
.status-processing { background-color: var(--warning-color); }
.status-delayed { background-color: var(--danger-color); }
.status-customs_check { background-color: #86909C; }
'''

# 创建assets目录并写入自定义CSS
import os

assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
if not os.path.exists(assets_dir):
    os.makedirs(assets_dir)

css_file_path = os.path.join(assets_dir, 'custom.css')
with open(css_file_path, 'w', encoding='utf-8') as f:
    f.write(custom_css)

# 添加自定义JavaScript
clientside_js = '''
// 自定义客户端JavaScript函数
window.dashboardUtils = {
    // 显示加载动画
    showLoading: function(elementId) {
        const element = document.getElementById(elementId);
        if (element) {
            element.innerHTML = '<div class="text-center py-4"><div class="loading-spinner mx-auto"></div><p class="mt-2">加载中...</p></div>';
        }
    },

    // 隐藏加载动画
    hideLoading: function(elementId) {
        const element = document.getElementById(elementId);
        if (element) {
            // 这里由Dash回调处理实际内容更新
        }
    },

    // 显示通知消息
    showNotification: function(message, type = 'info') {
        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 max-w-xs transition-all duration-300 opacity-0 transform translate-x-full`;

        // 设置样式基于类型
        let bgColor, iconClass;
        switch(type) {
            case 'success':
                bgColor = 'bg-green-500';
                iconClass = 'fas fa-check-circle';
                break;
            case 'error':
                bgColor = 'bg-red-500';
                iconClass = 'fas fa-exclamation-circle';
                break;
            case 'warning':
                bgColor = 'bg-yellow-500';
                iconClass = 'fas fa-exclamation-triangle';
                break;
            default:
                bgColor = 'bg-blue-500';
                iconClass = 'fas fa-info-circle';
        }

        notification.classList.add(bgColor, 'text-white');

        notification.innerHTML = `
            <div class="flex items-center">
                <i class="${iconClass} mr-2"></i>
                <span>${message}</span>
                <button class="ml-auto close-btn">&times;</button>
            </div>
        `;

        // 添加到文档
        document.body.appendChild(notification);

        // 显示通知
        setTimeout(() => {
            notification.classList.remove('opacity-0', 'translate-x-full');
        }, 10);

        // 自动关闭
        const timer = setTimeout(() => {
            notification.classList.add('opacity-0', 'translate-x-full');
            setTimeout(() => {
                if (document.body.contains(notification)) {
                    document.body.removeChild(notification);
                }
            }, 300);
        }, 5000);

        // 关闭按钮点击事件
        notification.querySelector('.close-btn').addEventListener('click', () => {
            clearTimeout(timer);
            notification.classList.add('opacity-0', 'translate-x-full');
            setTimeout(() => {
                if (document.body.contains(notification)) {
                    document.body.removeChild(notification);
                }
            }, 300);
        });
    },

    // 格式化日期时间
    formatDateTime: function(timestamp) {
        const date = new Date(timestamp * 1000);
        return date.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
    },

    // 表格行悬停效果
    enableTableHover: function(tableId) {
        const table = document.getElementById(tableId);
        if (table) {
            const rows = table.querySelectorAll('tbody tr');
            rows.forEach(row => {
                row.addEventListener('mouseenter', () => {
                    row.style.backgroundColor = '#f8f9fa';
                });
                row.addEventListener('mouseleave', () => {
                    row.style.backgroundColor = '';
                });
            });
        }
    }
};
'''

# 添加客户端JavaScript
app.clientside_callback(
    clientside_js,
    Output('dummy-output', 'children'),
    Input('dummy-input', 'value')
)

# 布局设计
app.layout = dbc.Container([
    # 隐藏的输入输出用于初始化客户端JS
    dcc.Input(id='dummy-input', value='init', style={'display': 'none'}),
    html.Div(id='dummy-output', style={'display': 'none'}),

    # 添加Interval组件用于自动刷新数据
    dcc.Interval(
        id='auto-refresh-interval',
        interval=5 * 1000,  # 5秒（以毫秒为单位）
        n_intervals=0
    ),

    # 页面头部
    html.Div([
        dbc.Row([
            dbc.Col([
                html.H1("物流追溯系统数据分析平台", className="text-center mb-2"),
                html.P("实时监控和分析您的物流数据", className="text-center text-muted")
            ], width=12)
        ]),
        dbc.Row([
            dbc.Col([
                html.Div(id='status-indicator', className="text-center mb-4")
            ], width=12)
        ])
    ], className="bg-white py-4 px-6 shadow-sm mb-6 dashboard-header"),

    # 导航标签页
    dbc.Tabs([
        # 概览标签
        dbc.Tab(label="数据概览", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("物流状态分布"),
                        dbc.CardBody(dcc.Graph(id='status-distribution-chart', className="graph-container"))
                    ], className="custom-card")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("运输方式分布"),
                        dbc.CardBody(dcc.Graph(id='transport-distribution-chart', className="graph-container"))
                    ], className="custom-card")
                ], md=6),
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("产品类型分布"),
                        dbc.CardBody(dcc.Graph(id='product-distribution-chart', className="graph-container"))
                    ], className="custom-card")
                ], width=12),
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        html.Span([html.I(className="fas fa-sync-alt mr-2"), "刷新数据"]),
                        id='refresh-data-btn',
                        color="primary",
                        className="mt-4 custom-button"
                    )
                ], width=12, className="text-center")
            ])
        ]),

        # 详细数据标签
        dbc.Tab(label="详细数据", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("查询物流信息"),
                        dbc.CardBody([
                            dbc.Input(id='shipment-id-input', placeholder='输入物流ID', type='text',
                                      className="custom-input"),
                            dbc.Button(
                                html.Span([html.I(className="fas fa-search mr-2"), "查询"]),
                                id='search-shipment-btn',
                                color="primary",
                                className="mt-2 custom-button"
                            ),
                            html.Div(id='shipment-details', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("按状态筛选"),
                        dbc.CardBody([
                            dcc.Dropdown(id='status-filter-dropdown', placeholder='选择状态', className="custom-input"),
                            html.Div(id='filtered-shipments', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6)
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(
                            html.Div([
                                "所有物流数据",
                                html.Span("（前10条）", className="text-sm text-muted ml-2")
                            ])
                        ),
                        dbc.CardBody(html.Div(id='all-shipments-table', className="custom-table"))
                    ], className="custom-card")
                ], width=12)
            ])
        ]),

        # 区块链验证标签
        dbc.Tab(label="区块链验证", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("数据完整性验证"),
                        dbc.CardBody([
                            dbc.Input(id='verify-shipment-id', placeholder='输入物流ID进行验证', type='text',
                                      className="custom-input"),
                            dbc.Button(
                                html.Span([html.I(className="fas fa-check-circle mr-2"), "验证"]),
                                id='verify-btn',
                                color="primary",
                                className="mt-2 custom-button"
                            ),
                            html.Div(id='verification-result', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("区块链信息"),
                        dbc.CardBody([
                            dbc.Button(
                                html.Span([html.I(className="fas fa-link mr-2"), "获取区块链信息"]),
                                id='get-blockchain-btn',
                                color="secondary",
                                className="custom-button"
                            ),
                            html.Div(id='blockchain-info', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6)
            ])
        ]),

        # 联邦学习标签
        dbc.Tab(label="联邦学习", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("运行联邦学习"),
                        dbc.CardBody([
                            dbc.Input(id='epochs-input', placeholder='输入训练轮数', type='number', value=1,
                                      className="custom-input"),
                            dbc.Button(
                                html.Span([html.I(className="fas fa-play mr-2"), "运行联邦学习"]),
                                id='run-fl-btn',
                                color="success",
                                className="mt-2 custom-button"
                            ),
                            html.Div(id='fl-result', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("全局模型"),
                        dbc.CardBody([
                            dbc.Button(
                                html.Span([html.I(className="fas fa-network-wired mr-2"), "获取全局模型"]),
                                id='get-model-btn',
                                color="info",
                                className="custom-button"
                            ),
                            html.Div(id='model-info', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6)
            ])
        ]),

        # 系统管理标签
        dbc.Tab(label="系统管理", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("数据管理"),
                        dbc.CardBody([
                            dbc.Input(id='generate-count', placeholder='生成数据数量', type='number', value=10,
                                      className="custom-input"),
                            dbc.Button(
                                html.Span([html.I(className="fas fa-database mr-2"), "生成数据"]),
                                id='generate-data-btn',
                                color="warning",
                                className="mt-2 custom-button"
                            ),
                            html.Div(id='generate-result', className="mt-4")
                        ])
                    ], className="custom-card")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("系统状态"),
                        dbc.CardBody([
                            html.Div([
                                html.P("后端API地址: ", className="mb-1"),
                                html.Code(f"{API_BASE_URL}", className="d-block mb-2")
                            ]),
                            html.Div([
                                html.P("前端运行端口: 8051", className="mb-1")
                            ]),
                            html.Div([
                                html.P("系统时间: ", className="mb-1"),
                                html.Span(id='system-time')
                            ]),
                            # 添加自动刷新设置
                            html.Div([
                                html.H5("自动刷新设置"),
                                dcc.Slider(
                                    id='refresh-interval-slider',
                                    min=2000,  # 最小2秒
                                    max=30000,  # 最大30秒
                                    step=1000,
                                    value=5000,  # 默认5秒
                                    marks={i: f'{i // 1000}s' for i in range(2000, 31000, 2000)},
                                    tooltip={'placement': 'bottom'}
                                ),
                                html.Div(id='last-update-time', className='mt-2 text-sm text-gray-600')
                            ], className='mt-4')
                        ])
                    ], className="custom-card")
                ], md=6)
            ])
        ])
    ], className="mb-6"),

    # 页脚
    html.Footer([
        html.Div([
            html.P("© 2025 物流追溯系统数据分析平台 | 版本 1.0.0", className="text-center text-muted")
        ], className="py-4")
    ], className="bg-white mt-auto")
], fluid=True, className="dashboard-container")


# 回调函数：自动和手动刷新所有数据
@app.callback(
    [Output('status-distribution-chart', 'figure'),
     Output('transport-distribution-chart', 'figure'),
     Output('product-distribution-chart', 'figure'),
     Output('all-shipments-table', 'children'),
     Output('status-filter-dropdown', 'options')],
    [Input('auto-refresh-interval', 'n_intervals'),
     Input('refresh-data-btn', 'n_clicks')]
)
def update_all_data(n_intervals, n_clicks):
    """自动和手动刷新所有数据"""
    # 防止初始加载时执行
    if n_intervals == 0 and not n_clicks:
        # 初始化图表
        empty_fig = px.bar(title="暂无数据")
        empty_fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return empty_fig, empty_fig, empty_fig, html.P("暂无数据"), []

    # 获取所有需要的数据
    try:
        # 更新状态分布
        status_fig = update_status_distribution(n_intervals)

        # 更新运输方式分布
        transport_fig = update_transport_distribution(n_intervals)

        # 更新产品类型分布
        product_fig = update_product_distribution(n_intervals)

        # 更新物流表格和状态选项
        shipments_table, status_options = update_all_shipments_table(n_intervals)

        return status_fig, transport_fig, product_fig, shipments_table, status_options

    except Exception as e:
        print(f"更新数据时出错: {str(e)}")
        # 返回空图表和提示信息
        empty_fig = px.pie(values=[1], names=['无数据'], title='暂无数据')
        error_table = html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"),
                      f"数据更新错误: {str(e)}"], className="d-flex items-center")
        ])
        return empty_fig, empty_fig, empty_fig, error_table, []


# 回调函数：状态分布图表
# 移除重复的回调装饰器
def update_status_distribution(n_intervals):
    try:
        response = requests.get(f"{API_BASE_URL}/analytics/status_distribution")
        data = response.json()
        df = pd.DataFrame(list(data.items()), columns=['Status', 'Count'])

        # 状态中文名映射
        status_names = {
            'in_transit': '运输中',
            'delivered': '已送达',
            'processing': '处理中',
            'delayed': '已延迟',
            'customs_check': '海关检查'
        }
        df['Status'] = df['Status'].map(status_names)

        # 自定义颜色
        colors = ['#165DFF', '#00B42A', '#FF7D00', '#F53F3F', '#86909C']

        fig = px.bar(df, x='Status', y='Count', title='物流状态分布', color='Status', color_discrete_sequence=colors)
        fig.update_layout(
            title_font=dict(size=16, color='#1D2129'),
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=40, r=40, t=60, b=40),
            hovermode='x unified',
            transition_duration=500
        )
        return fig
    except Exception as e:
        fig = px.bar(title=f"错误: {str(e)}")
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig


# 回调函数：运输方式分布图表
# 移除重复的回调装饰器
def update_transport_distribution(n_intervals):
    try:
        response = requests.get(f"{API_BASE_URL}/analytics/transport_distribution")
        data = response.json()
        df = pd.DataFrame(list(data.items()), columns=['Transport', 'Count'])

        # 运输方式中文名映射
        transport_names = {
            'truck': '卡车',
            'ship': '船舶',
            'plane': '飞机',
            'train': '火车'
        }
        df['Transport'] = df['Transport'].map(transport_names)

        # 自定义颜色
        colors = ['#165DFF', '#722ED1', '#0FC6C2', '#00B42A']

        fig = px.pie(df, values='Count', names='Transport', title='运输方式分布', color='Transport',
                     color_discrete_sequence=colors)
        fig.update_layout(
            title_font=dict(size=16, color='#1D2129'),
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=40, r=40, t=60, b=40),
            transition_duration=500
        )
        fig.update_traces(
            textinfo='label+percent',
            hoverinfo='label+value+percent',
            hole=.3
        )
        return fig
    except Exception as e:
        fig = px.pie(title=f"错误: {str(e)}")
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig


# 回调函数：产品类型分布图表
# 移除重复的回调装饰器
def update_product_distribution(n_intervals):
    try:
        response = requests.get(f"{API_BASE_URL}/analytics/product_distribution")
        data = response.json()
        df = pd.DataFrame(list(data.items()), columns=['Product', 'Count'])

        # 产品类型中文名映射
        product_names = {
            'electronics': '电子产品',
            'food': '食品',
            'clothing': '服装',
            'medicine': '药品',
            'furniture': '家具'
        }
        df['Product'] = df['Product'].map(product_names)

        # 自定义颜色
        colors = ['#165DFF', '#722ED1', '#F7BA1E', '#F53F3F', '#00B42A']

        fig = px.bar(df, x='Product', y='Count', title='产品类型分布', color='Product', color_discrete_sequence=colors)
        fig.update_layout(
            title_font=dict(size=16, color='#1D2129'),
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=40, r=40, t=60, b=40),
            hovermode='x unified',
            transition_duration=500
        )
        return fig
    except Exception as e:
        fig = px.bar(title=f"错误: {str(e)}")
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig


# 回调函数：获取所有物流数据表格
# 移除重复的回调装饰器
def update_all_shipments_table(n_intervals):
    try:
        response = requests.get(f"{API_BASE_URL}/data/shipments")
        shipments = response.json()

        if not shipments:
            return [html.P("暂无数据"), []]

        # 提取前10条数据用于表格展示
        display_shipments = shipments[:10]

        # 表头映射（中文）
        column_names = {
            'shipment_id': '物流ID',
            'product_type': '产品类型',
            'weight': '重量',
            'quantity': '数量',
            'origin': '出发地',
            'destination': '目的地',
            'status': '状态',
            'transport_type': '运输方式',
            'distance': '距离',
            'timestamp': '时间戳'
        }

        # 创建表格
        table_header = [
            html.Thead(html.Tr([html.Th(column_names.get(key, key)) for key in display_shipments[0].keys()]))
        ]
        rows = []
        for shipment in display_shipments:
            formatted_shipment = shipment.copy()
            # 格式化时间戳
            if 'timestamp' in formatted_shipment:
                formatted_shipment['timestamp'] = datetime.fromtimestamp(formatted_shipment['timestamp']).strftime(
                    '%Y-%m-%d %H:%M:%S')

            # 状态中文名
            if 'status' in formatted_shipment:
                status_names = {
                    'in_transit': '运输中',
                    'delivered': '已送达',
                    'processing': '处理中',
                    'delayed': '已延迟',
                    'customs_check': '海关检查'
                }
                formatted_shipment['status'] = status_names.get(formatted_shipment['status'],
                                                                formatted_shipment['status'])

            row = html.Tr([html.Td(formatted_shipment[key]) for key in formatted_shipment.keys()])
            rows.append(row)
        table_body = [html.Tbody(rows)]

        # 获取所有状态选项
        statuses = list(set([shipment['status'] for shipment in shipments]))
        status_options = [{'label': column_names.get(status, status), 'value': status} for status in statuses]

        return [dbc.Table(table_header + table_body, striped=True, hover=True), status_options]
    except Exception as e:
        return [html.P(f"错误: {str(e)}"), []]


# 回调函数：查询特定物流数据
@callback(
    Output('shipment-details', 'children'),
    [Input('search-shipment-btn', 'n_clicks')],
    [State('shipment-id-input', 'value')]
)
def get_shipment_details(n_clicks, shipment_id):
    if not n_clicks or not shipment_id:
        return html.P("请输入物流ID并点击查询")

    try:
        # 显示加载状态
        app.clientside_callback(
            "function(n_clicks) { window.dashboardUtils.showLoading('shipment-details'); return ''; }",
            Output('dummy-output', 'children'),
            Input('search-shipment-btn', 'n_clicks')
        )

        response = requests.get(f"{API_BASE_URL}/data/shipments/{shipment_id}")
        if response.status_code == 404:
            return html.Div([
                html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), "未找到该物流信息"],
                         className="d-flex items-center")
            ])

        shipment = response.json()

        # 数据格式化和中文名映射
        column_names = {
            'shipment_id': '物流ID',
            'product_type': '产品类型',
            'weight': '重量',
            'quantity': '数量',
            'origin': '出发地',
            'destination': '目的地',
            'status': '状态',
            'transport_type': '运输方式',
            'distance': '距离',
            'timestamp': '时间戳'
        }

        # 状态中文名
        status_names = {
            'in_transit': '运输中',
            'delivered': '已送达',
            'processing': '处理中',
            'delayed': '已延迟',
            'customs_check': '海关检查'
        }

        # 创建详情卡片
        details = []
        for key, value in shipment.items():
            # 格式化时间戳
            if key == 'timestamp':
                value = datetime.fromtimestamp(value).strftime('%Y-%m-%d %H:%M:%S')
            # 状态转换
            elif key == 'status':
                value = status_names.get(value, value)

            details.append(
                html.Div([
                    html.Span(f"{column_names.get(key, key)}: ", className="font-weight-bold"),
                    html.Span(f"{value}")
                ], className="mb-2")
            )

        return dbc.Card([
            dbc.CardHeader(html.H5("物流详情")),
            dbc.CardBody(details)
        ])
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：按状态筛选物流数据
@callback(
    Output('filtered-shipments', 'children'),
    [Input('status-filter-dropdown', 'value')]
)
def filter_shipments_by_status(status):
    if not status:
        return html.P("请选择状态")

    try:
        response = requests.get(f"{API_BASE_URL}/data/shipments/status/{status}")
        shipments = response.json()

        if not shipments:
            return html.Div([
                html.Div([html.I(className="fas fa-info-circle text-info mr-2"), f"没有状态为{status}的物流信息"],
                         className="d-flex items-center")
            ])

        # 创建表格
        table_header = [
            html.Thead(html.Tr([html.Th('物流ID'), html.Th('产品类型'), html.Th('出发地'), html.Th('目的地')]))
        ]
        rows = []
        for shipment in shipments[:10]:  # 只显示前10条
            row = html.Tr([
                html.Td(shipment.get('shipment_id', '')),
                html.Td(shipment.get('product_type', '')),
                html.Td(shipment.get('origin', '')),
                html.Td(shipment.get('destination', ''))
            ])
            rows.append(row)
        table_body = [html.Tbody(rows)]

        return dbc.Table(table_header + table_body, striped=True, hover=True, className="custom-table")
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：验证物流数据
@callback(
    Output('verification-result', 'children'),
    [Input('verify-btn', 'n_clicks')],
    [State('verify-shipment-id', 'value')]
)
def verify_shipment_data(n_clicks, shipment_id):
    if not n_clicks or not shipment_id:
        return html.P("请输入物流ID并点击验证")

    try:
        response = requests.get(f"{API_BASE_URL}/blockchain/verify/{shipment_id}")
        result = response.json()

        if result['verified']:
            return html.Div([
                html.Div([html.I(className="fas fa-check-circle text-success mr-2"), "数据完整性验证通过！"],
                         className="d-flex items-center")
            ])
        else:
            return html.Div([
                html.Div([html.I(className="fas fa-times-circle text-danger mr-2"),
                          f"数据完整性验证失败: {result['message']}"], className="d-flex items-center")
            ])
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：获取区块链信息
@callback(
    Output('blockchain-info', 'children'),
    [Input('get-blockchain-btn', 'n_clicks')]
)
def get_blockchain_info(n_clicks):
    if not n_clicks:
        return html.P("点击按钮获取区块链信息")

    try:
        response = requests.get(f"{API_BASE_URL}/blockchain/chain")
        chain = response.json()

        info = [html.H4(f"区块链长度: {len(chain)}")]
        # 只显示前2个区块的详细信息
        for block in chain[:2]:
            block_info = html.Div([
                html.H5(f"区块 #{block['index']}"),
                html.P(f"时间戳: {datetime.fromtimestamp(block['timestamp'])}"),
                html.P(f"哈希值: {block['hash'][:20]}..."),
                html.P(f"前一个哈希: {block['previous_hash'][:20]}..."),
                html.Hr()
            ])
            info.append(block_info)

        return dbc.Card([
            dbc.CardHeader(html.H5("区块链详情")),
            dbc.CardBody(info)
        ])
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：运行联邦学习
@callback(
    Output('fl-result', 'children'),
    [Input('run-fl-btn', 'n_clicks')],
    [State('epochs-input', 'value')]
)
def run_federated_learning(n_clicks, epochs):
    if not n_clicks or not epochs:
        return html.P("请输入训练轮数并点击运行")

    try:
        response = requests.post(f"{API_BASE_URL}/federated/run", json={'epochs': epochs})
        result = response.json()

        if 'error' in result:
            return html.Div([
                html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {result['error']}"],
                         className="d-flex items-center")
            ])

        return dbc.Card([
            dbc.CardHeader(html.H5("联邦学习结果")),
            dbc.CardBody([
                html.P(f"联邦学习完成！", className="font-weight-bold"),
                html.P(f"平均损失: {result['avg_loss']}"),
                html.P(f"平均准确率: {result['avg_accuracy']}"),
                html.P(f"更新节点数: {result['nodes_updated']}")
            ])
        ])
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：获取全局模型
@callback(
    Output('model-info', 'children'),
    [Input('get-model-btn', 'n_clicks')]
)
def get_global_model_info(n_clicks):
    if not n_clicks:
        return html.P("点击按钮获取全局模型信息")

    try:
        response = requests.get(f"{API_BASE_URL}/federated/model")
        model = response.json()

        info = [html.H4(model['name'])]
        info.append(html.P("权重矩阵形状:"))
        for i, weight in enumerate(model['weights']):
            if isinstance(weight, list):
                if isinstance(weight[0], list):
                    shape = f"{len(weight)}x{len(weight[0])}"
                else:
                    shape = f"{len(weight)}"
                info.append(html.P(f"层 {i + 1}: {shape}"))

        return dbc.Card([
            dbc.CardHeader(html.H5("全局模型信息")),
            dbc.CardBody(info)
        ])
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：生成数据
@callback(
    Output('generate-result', 'children'),
    [Input('generate-data-btn', 'n_clicks')],
    [State('generate-count', 'value')]
    )
def generate_more_data(n_clicks, count):
    if not n_clicks or not count:
        return html.P("请输入数据数量并点击生成")

    try:
        response = requests.post(f"{API_BASE_URL}/generate_data", json={'count': count})
        result = response.json()

        # 直接返回HTML内容，通知功能已通过全局客户端回调实现
        return html.Div([
            html.Div([html.I(className="fas fa-check-circle text-success mr-2"),
                      f"成功生成 {result['generated_count']} 条数据！"], className="d-flex items-center")
        ])
    except Exception as e:
        return html.Div([
            html.Div([html.I(className="fas fa-exclamation-circle text-danger mr-2"), f"错误: {str(e)}"],
                     className="d-flex items-center")
        ])


# 回调函数：定时更新系统时间
@app.callback(
    Output('system-time', 'children'),
    Input('dummy-input', 'value')
)
def update_system_time(value):
    # 简化实现，移除内部的回调
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


# 添加系统状态监控回调，显示最后更新时间
@app.callback(
    Output('last-update-time', 'children'),
    [Input('auto-refresh-interval', 'n_intervals')]
)
def update_last_update_time(n_intervals):
    if n_intervals > 0:
        return f"最后更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    return "等待数据更新..."


# 添加滑块控制自动刷新间隔的回调
@app.callback(
    Output('auto-refresh-interval', 'interval'),
    [Input('refresh-interval-slider', 'value')]
)
def update_refresh_interval(value):
    return value


# 应用启动
if __name__ == '__main__':
    app.run(debug=True, port=8051)