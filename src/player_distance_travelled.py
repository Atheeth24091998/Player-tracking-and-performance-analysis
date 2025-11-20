####################################################################################
"""
Filename: player_distance_travelled.py

Author(s):
1.0 --> Atheeth Naik in 05/02/2025

History:
1.0 --> Initial version for calculating player distance, avg/max speed

"""
####################################################################################
# Import required librariers

import numpy as np

####################################################################################
# Function: calculate_distance
#
# Purpose:
# This function calculates the Euclidean distance between two points (x1, y1) and
# (x2, y2) using the Euclidean distance formula.
#
# Returns:
# - float: The Euclidean distance between the two points.
####################################################################################
def calculate_distance(x1, y1, x2, y2):

    return np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


####################################################################################
# Function: calculate_max_speed
#
# Purpose:
# This function calculates the maximum speed of a player based on their position
# data over a sequence of 30 frames.
#
# Returns:
# - float: The maximum speed of the player in meters per second.
####################################################################################
def calculate_max_speed(player_positions, fps):

    scale_factor = 0.01645  # Hardcoded scale factor for pixel-to-meter conversion
    max_speed = 0

    # Calculate total distance for every 30 frames (1 second)
    num_frames = len(player_positions)
    for i in range(num_frames - 30):  # Loop through every 30 frames (1 second)
        # Check if player is continuously detected for 30 frames (1 second)
        detected_for_one_second = True
        for j in range(i, i + 30):
            if player_positions[j][0] is None or player_positions[j][1] is None:  # Player not detected
                detected_for_one_second = False
                break

        if detected_for_one_second:
            total_distance = 0
            for j in range(i, i + 30):  # Calculate distance over the next 30 frames
                x1, y1, _ = player_positions[j]
                x2, y2, _ = player_positions[j + 1] if j + 1 < num_frames else (x1, y1)
                pixel_distance = calculate_distance(x1, y1, x2, y2)
                real_world_distance = pixel_distance * scale_factor  # Convert to meters
                total_distance += real_world_distance

            # Speed is distance over time (1 second for every 30 frames at 30 FPS)
            speed = total_distance / 1  # Time is 1 second for 30 frames
            max_speed = max(max_speed, speed)

    return max_speed


####################################################################################
# Function: calculate_avg_speed
#
# Purpose:
# This function calculates the average speed of the player based on their positions
# over a sequence of frames.
#
# Returns:
# - float: The average speed of the player in meters per second.
####################################################################################
def calculate_avg_speed(player_positions, fps):

    scale_factor = 0.01645  # Hardcoded scale factor for pixel-to-meter conversion
    total_distance = 0
    num_valid_frames = 0

    # Calculate total distance for every 30 frames (1 second)
    num_frames = len(player_positions)
    for i in range(num_frames - 30):  # Loop through every 30 frames (1 second)
        # Check if player is continuously detected for 30 frames (1 second)
        detected_for_one_second = True
        for j in range(i, i + 30):
            if player_positions[j][0] is None or player_positions[j][1] is None:  # Player not detected
                detected_for_one_second = False
                break

        if detected_for_one_second:
            total_distance_for_frame = 0
            for j in range(i, i + 30):  # Calculate distance over the next 30 frames
                x1, y1, _ = player_positions[j]
                x2, y2, _ = player_positions[j + 1] if j + 1 < num_frames else (x1, y1)
                pixel_distance = calculate_distance(x1, y1, x2, y2)
                real_world_distance = pixel_distance * scale_factor  # Convert to meters
                total_distance_for_frame += real_world_distance

            total_distance += total_distance_for_frame
            num_valid_frames += 1

    # Average speed is total distance over total time (1 second for each 30 frames)
    average_speed = total_distance / num_valid_frames if num_valid_frames > 0 else 0
    return average_speed


####################################################################################
# Function: calculate_total_distance
#
# Purpose:
# This function calculates the total distance traveled by the player after all frames.
#
# Returns:
# - float: The total distance traveled by the player in meters.
####################################################################################
def calculate_total_distance(player_positions):

    scale_factor = 0.01645  # Hardcoded scale factor
    total_distance = 0  # To store the cumulative distance
    last_x, last_y = player_positions[0][0], player_positions[0][1]  # Start from the first frame's position

    for i in range(1, len(player_positions)):
        x2, y2, _ = player_positions[i]
        pixel_distance = calculate_distance(last_x, last_y, x2, y2)
        real_world_distance = pixel_distance * scale_factor  # Convert pixel to meters
        total_distance += real_world_distance
        last_x, last_y = x2, y2  # Update the last position
    return total_distance

