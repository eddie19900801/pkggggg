# 后续识别模块可以通过此模块将窗口区域映射为坐标点（按钮位、坐位等）
# 这里先保留接口
def get_player_region(seat_id: int, window_width: int, window_height: int):
    # 示例：返回玩家第 seat_id 个坐位在窗口中的坐标区域
    return (100, 100, 200, 150)  # x, y, w, h
