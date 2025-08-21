from server import app
from dash.dependencies import Input, Output, State
import feffery_antd_components as fac
import feffery_utils_components as fuc
from uuid import uuid4
from dash import ctx
from database.sql_db.dao import dao_sys
import dash

# 合并的详情按钮和分页处理回调
@app.callback(
    [
        Output('task-detail-modal', 'visible'),
        Output('detail-table', 'data'),
        Output('detail-table', 'pagination'),
        Output('detail-table-loading', 'spinning'),
    ],
    [
        Input('table-click-event-demo', 'nClicks'),
        Input('table-click-event-demo', 'clickedData'),
        Input('detail-table', 'pagination'),
        Input('task-detail-modal', 'visible'),
    ],
    [
        State('table-click-event-demo', 'clickedData'),
    ],
    prevent_initial_call='initial_duplicate',
)
def handle_detail_and_pagination(n_clicks, clicked_data, pagination, modal_visible, clicked_data_state):
    """处理详情按钮点击和分页事件"""
    # 添加调试信息
    print(f"回调被触发 - triggered_id: {ctx.triggered_id}")
    print(f"n_clicks: {n_clicks}, clicked_data: {clicked_data}")
    print(f"pagination: {pagination}, modal_visible: {modal_visible}")
    
    # 获取触发回调的组件ID
    triggered_id = ctx.triggered_id
    
    # 如果是详情按钮点击
    if triggered_id in ['table-click-event-demo']:
        print(f"处理详情按钮点击事件")
        if not clicked_data:
            print("没有clicked_data数据")
            return False, [], {'total': 0, 'current': 1, 'pageSize': 20}, False
        
        # 检查是否是详情按钮点击
        if not isinstance(clicked_data, dict) or 'custom' not in clicked_data:
            print(f"clicked_data格式不正确: {clicked_data}")
            return False, [], {'total': 0, 'current': 1, 'pageSize': 20}, False
        
        custom_data = clicked_data.get('custom', '')
        if not custom_data.startswith('detail:'):
            print(f"不是详情按钮点击: {custom_data}")
            return False, [], {'total': 0, 'current': 1, 'pageSize': 20}, False
        
        syscode = custom_data.replace('detail:', '')
        print(f"解析到系统编码: {syscode}")
        
        try:
            # 获取该系统的所有任务信息
            task_data = dao_sys.get_all_task_info_by_syscode(syscode)
            print(f"成功获取 {len(task_data)} 条任务数据")
            
            # 更新分页信息
            pagination = {
                'total': len(task_data),
                'current': 1,
                'pageSize': 20,
                'showSizeChanger': True,
                'pageSizeOptions': [20, 50, 100],
                'position': 'bottomCenter',
                'showQuickJumper': True,
            }
            
            return True, task_data, pagination, False
            
        except Exception as e:
            print(f"获取系统 {syscode} 的任务详情失败: {e}")
            return True, [], {'total': 0, 'current': 1, 'pageSize': 20}, False
    
    # 如果是分页或弹窗可见性变化
    elif triggered_id in ['detail-table', 'task-detail-modal']:
        print(f"处理分页或弹窗可见性变化")
        if not modal_visible or not clicked_data_state or not isinstance(clicked_data_state, dict):
            print("弹窗不可见或没有有效的点击数据")
            return dash.no_update, [], False
        
        custom_data = clicked_data_state.get('custom', '')
        if not custom_data.startswith('detail:'):
            print("没有有效的系统编码")
            return dash.no_update, [], False
        
        syscode = custom_data.replace('detail:', '')
        print(f"分页处理系统编码: {syscode}")
        
        try:
            # 获取该系统的所有任务信息
            all_task_data = dao_sys.get_all_task_info_by_syscode(syscode)
            
            if not pagination:
                return dash.no_update, all_task_data, dash.no_update, False
            
            current = pagination.get("current", 1)
            page_size = pagination.get("pageSize", 20)
            start_idx = (current - 1) * page_size
            end_idx = start_idx + page_size
            
            # 分页数据
            page_data = all_task_data[start_idx:end_idx]
            print(f"分页数据: 第{current}页，共{len(page_data)}条")
            
            return dash.no_update, page_data, dash.no_update, False
            
        except Exception as e:
            print(f"处理详情表格分页失败: {e}")
            return dash.no_update, [], dash.no_update, False
    
    # 默认情况
    print("未匹配到任何触发条件")
    return dash.no_update, dash.no_update, dash.no_update, dash.no_update
