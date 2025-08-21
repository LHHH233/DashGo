from server import app
from dash.dependencies import Input, Output, State
import feffery_antd_components as fac
import feffery_utils_components as fuc
from uuid import uuid4
from dash import ctx, dcc
from database.sql_db.dao import dao_sys
import dash
from dash import set_props
from urllib.parse import quote

# 详情按钮点击处理回调
@app.callback(
    [
        Output('detail-redirect-container', 'children'),
    ],
    [
        Input('table-click-event-demo', 'nClicksButton'),
    ],
    [
        State('table-click-event-demo', 'clickedCustom'),
        State('table-click-event-demo', 'recentlyButtonClickedRow'),
    ],
    prevent_initial_call=True,
)
def handle_detail_button_click(nClicksButton, clickedCustom, recentlyButtonClickedRow):
    """处理详情按钮点击事件，跳转到系统详情页面"""
    print(f"=== 详情按钮点击回调被触发 ===")
    print(f"触发组件ID: {ctx.triggered_id}")
    print(f"nClicksButton: {nClicksButton}")
    print(f"clickedCustom: {clickedCustom}")
    print(f"recentlyButtonClickedRow: {recentlyButtonClickedRow}")
    
    if not clickedCustom:
        print("没有clickedCustom数据")
        return [dash.no_update]
    
    if not clickedCustom.startswith('detail:'):
        print(f"不是详情按钮点击: {clickedCustom}")
        return [dash.no_update]
    
    # 解析系统编码和系统名称
    try:
        parts = clickedCustom.split(':')
        print(f"分割后的parts: {parts}")
        
        if len(parts) >= 3:
            syscode = parts[1]
            sysname = parts[2]
        else:
            syscode = parts[1]
            sysname = '未知系统'
        
        print(f"解析到系统编码: {syscode}, 系统名称: {sysname}")
        
        # URL 编码
        encoded_syscode = quote(syscode)
        encoded_sysname = quote(sysname)
        
        # 设置跳转：pathname + search
        pathname = '/sysmanage/system_detail'
        search = f"?syscode={encoded_syscode}&sysname={encoded_sysname}"
        print(f"调用set_props前: pathname={pathname}, search={search}")
        set_props('main-dcc-url', {'pathname': pathname, 'search': search})
        print("调用set_props后: 已设置 main-dcc-url")
        
        return [dash.no_update]
        
    except Exception as e:
        print(f"处理详情按钮点击失败: {e}")
        import traceback
        traceback.print_exc()
        return [dash.no_update]
