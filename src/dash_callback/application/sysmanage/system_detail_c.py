from server import app
from dash.dependencies import Input, Output, State
import dash
from database.sql_db.dao import dao_sys


# 分页变化时，按页拉取 TInfo（服务端分页）
@app.callback(
    Output('system-detail-table', 'data'),
    [
        Input('system-detail-pagination', 'current'),
        Input('system-detail-pagination', 'pageSize'),
    ],
    State('system-detail-syscode-store', 'data'),
    prevent_initial_call=True,
)
def load_page_data(current: int, pageSize: int, syscode: str):
    if not syscode:
        raise dash.exceptions.PreventUpdate

    # 转换为后端分页参数
    current = current or 1
    pageSize = pageSize or 20
    pageno = max(current - 1, 0)

    total_count, page_data = dao_sys.get_sys_info_data(syscode=syscode, pageno=pageno, rows=pageSize)

    def to_badge(value: str):
        key = (value or '').strip().lower()
        color = '#d9d9d9'
        if key in ('info', '信息', 'i'):
            color = '#52c41a'
        elif key in ('task', 't'):
            color = '#faad14'
        elif key in ('warning', 'warn', 'w'):
            color = '#ff4d4f'
        from dash import html
        return html.Span(style={
            'display': 'inline-block',
            'width': '16px',
            'height': '16px',
            'borderRadius': '50%',
            'backgroundColor': color,
            'boxShadow': '0 0 0 2px rgba(255, 255, 255, 0.45)'
        })

    return [
        {
            'key': f"{i['infotime']}_{i['infotype']}_{idx}",
            'infotime': i['infotime'],
            'infotype': to_badge(i['infotype']),
            'infotext': i['infotext'],
        }
        for idx, i in enumerate(page_data)
    ]


