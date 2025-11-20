####################################################################################
"""
Filename: tracker.py

Author(s):
1.0 --> Atheeth Naik in 05/02/2025

History:
1.0 --> Initial version for calculating IOU when there are many predictions for a single frame

"""
####################################################################################
from deep_sort_realtime.deepsort_tracker import DeepSort

def calculate_iou(x1_1, y1_1, x2_1, y2_1, x1_2, y1_2, x2_2, y2_2):
    inter_x1 = max(x1_1, x1_2)
    inter_y1 = max(y1_1, y1_2)
    inter_x2 = min(x2_1, x2_2)
    inter_y2 = min(y2_1, y2_2)

    inter_width = max(0, inter_x2 - inter_x1)
    inter_height = max(0, inter_y2 - inter_y1)
    inter_area = inter_width * inter_height

    area_1 = (x2_1 - x1_1) * (y2_1 - y1_1)
    area_2 = (x2_2 - x1_2) * (y2_2 - y1_2)

    union_area = area_1 + area_2 - inter_area

    if union_area == 0:
        return 0.0
    return inter_area / union_area
