####################################################################################
"""
Filename: yolo_player.py

Author(s):
1.0 --> Atheeth Naik in 05/02/2025

History:
1.0 --> Initial version for generating player tracking using Yolo and DeepSort

"""
####################################################################################

import torch
import cv2
import logging
import numpy as np
from tracker import DeepSort
from ultralytics import YOLO
from filterpy.kalman import KalmanFilter

# Setting up logging (for debugging & tracking issues)
logging.basicConfig(level=logging.INFO)


class KalmanTracker:
    """ Uses Kalman Filters to predict player positions when YOLO fails.

    - If YOLO (AI detection) loses track of a player, this filter **estimates**
      where they should be based on their last known movement.
    """

    def __init__(self):
        self.kf = KalmanFilter(dim_x=4, dim_z=2)  # 4D state (x, y, vx, vy), 2D measurement (x, y)

        #  Prediction model (assuming players move at constant speed)
        self.kf.F = np.array([[1, 0, 1, 0],
                              [0, 1, 0, 1],
                              [0, 0, 1, 0],
                              [0, 0, 0, 1]])

        #  Measurement model (we only measure position, not speed)
        self.kf.H = np.array([[1, 0, 0, 0],
                              [0, 1, 0, 0]])

        #  Uncertainty settings:
        self.kf.P *= 1000.0  # Large initial uncertainty
        self.kf.R = np.array([[5, 0], [0, 5]])  # Lower noise in measurements
        self.kf.Q = np.eye(4) * 0.1  # Smoother predictions

        #  State initialization
        self.kf.x = np.zeros((4, 1))  # Default to position (0,0) until first detection
        self.is_initialized = False
        self.prev_measurement = None  # Stores last known position

    def update(self, measurement):
        """ Updates the Kalman Filter with new player position data."""
        if not self.is_initialized:
            self.kf.x[:2] = measurement.reshape(2, 1)  # Set initial position
            self.is_initialized = True
        else:
            if self.prev_measurement is not None:
                velocity = measurement - self.prev_measurement  # Estimate speed
                self.kf.x[2:] = velocity.reshape(2, 1)

            self.kf.update(measurement)

        self.prev_measurement = measurement  # Store for next frame

    def predict(self):
        """ Predicts where the player should be in the next frame."""
        if not self.is_initialized:
            return np.array([0, 0])  # No prediction if no initialization

        self.kf.predict()
        return self.kf.x[:2].flatten()  # Return predicted (x, y) position


def calculate_iou(x1_1, y1_1, x2_1, y2_1, x1_2, y1_2, x2_2, y2_2):
    """ Computes IoU (Intersection over Union) between two bounding boxes.

    - IoU tells us **how much two boxes overlap**.
    - This is used to match AI detections with tracking predictions.
    """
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

    return inter_area / union_area if union_area else 0.0


class PlayerTracker:
    """ Detects and tracks players using AI, Kalman Filters, and DeepSORT."""

    def __init__(self, model_path, KalmanPlayer_Status):
        #  Load YOLO model (used to detect players)
        self.model = YOLO(model_path)

        #  Choose the best computing device
        self.device = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'

        #  Initialize DeepSORT for tracking (helps keep track of detected players)
        self.deepsort = DeepSort(max_age=50, nn_budget=100, nms_max_overlap=1.0, max_cosine_distance=0.4)
        self.KalmanPlayer_Status = KalmanPlayer_Status  # Enable/Disable Kalman filtering

        logging.info(f'Using device: {self.device}')

        self.kalman_tracker = KalmanTracker()
        self.player_positions = []

        #  Default player size (used when Kalman filter is predicting)
        self.last_bbox_width = 40
        self.last_bbox_height = 80

    def track_players(self, frame, frame_count):
        """ Detect and track players in a video frame.

        **Priority Order**:
         **YOLO AI detections** (best accuracy)
         **DeepSORT tracker** (filters unreliable YOLO detections)
         **Kalman Filter predictions** (when YOLO loses track)
        """
        results = self.model(frame, conf=0.7)  # Detect players
        detections = results[0].boxes.xyxy.cpu().numpy()
        confidences = results[0].boxes.conf.cpu().numpy()
        classes = results[0].boxes.cls.cpu().numpy()

        player_class_id = 0  # Assume "player" is class 0
        player_detections = [
            (det, confidence) for det, confidence, class_id in zip(detections, confidences, classes)
            if class_id == player_class_id
        ]

        selected_track = None
        final_x, final_y = None, None

        if player_detections:
            #  Select the best player detection (highest confidence)
            best_detection = max(player_detections, key=lambda d: d[1], default=None)
            if best_detection:
                bbox, _ = best_detection
                left, top, right, bottom = bbox
                best_x1, best_y1, best_x2, best_y2 = left, top, right, bottom

                #  Store last known bounding box width & height
                self.last_bbox_width = best_x2 - best_x1
                self.last_bbox_height = best_y2 - best_y1

                #  Use DeepSORT tracker to refine detection
                dets_for_deepsort = [([left, top, right - left, bottom - top], _, player_class_id)]
                tracks = self.deepsort.update_tracks(dets_for_deepsort, frame=frame)

                for track in tracks:
                    if not track.is_confirmed():
                        continue
                    track_bbox = track.to_tlbr()
                    iou = calculate_iou(best_x1, best_y1, best_x2, best_y2, *track_bbox)

                    if iou > 0.5:  # Accept track if IoU is high
                        selected_track = track
                        break

        if selected_track:
            #  If we found a valid player track (DeepSORT confirmed it)
            x1, y1, x2, y2 = selected_track.to_tlbr()  # Get bounding box coordinates
            final_x, final_y = (x1 + x2) / 2, (y1 + y2) / 2  # Calculate the center of the bounding box

            if self.KalmanPlayer_Status:
                #  If Kalman tracking is enabled, update it with this new position
                self.kalman_tracker.update(np.array([final_x, final_y]))

        else:
            if self.KalmanPlayer_Status:
                #  No valid tracking → Use Kalman Filter to predict the player's location
                final_x, final_y = self.kalman_tracker.predict()

                #  Reconstruct a bounding box around the predicted position
                x1 = final_x - self.last_bbox_width / 2
                y1 = final_y - self.last_bbox_height / 2
                x2 = final_x + self.last_bbox_width / 2
                y2 = final_y + self.last_bbox_height / 2
            else:
                #  Kalman tracking is disabled, and we have no reliable data → Skip tracking
                return frame, self.player_positions

        #  Save player position and draw bounding box
        self.player_positions.append(((x1 + x2) / 2, (y1 + y2) / 2, frame_count))
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
        cv2.putText(frame, "Player", (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        return frame, self.player_positions
