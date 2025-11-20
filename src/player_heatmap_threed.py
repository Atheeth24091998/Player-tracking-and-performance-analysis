####################################################################################
"""
Filename: player_heatmap_threed.py

Author(s):
1.0 --> Atheeth Naik in 05/02/2025

History:
1.0 --> Initial version for generating player 3D heatmap for position

"""
####################################################################################
# Import required librariers

import numpy as np
import plotly.graph_objects as go
import os
import plotly.io as pio

####################################################################################
# Function: generate_heatmap3d
#
# Purpose:
# This function generates a 3D heatmap of player movement within a circular room.
# It overlays four concentric circular regions to analyze movement density.
#
# Returns:
# - None: The function performs visualization and saves the results without returning a value.
####################################################################################
def generate_heatmap3d(player_positions,file_name):
    # Extract only the filename (without extension)
    base_name = os.path.splitext(os.path.basename(file_name))[0]

    most_common_radius = 182

    most_common_circle_x = 208

    most_common_circle_y = 188

    center_x, center_y = most_common_circle_x, most_common_circle_y
    radius = most_common_radius

    grid_size = 5
    room_diameter = 2 * radius
    num_cols = int(room_diameter // grid_size)
    num_rows = int(room_diameter // grid_size)

    heatmap = np.zeros((num_rows, num_cols), dtype=np.float32)
    offset_x = center_x - radius
    offset_y = center_y - radius

    for position in player_positions:
        player_x, player_y, _ = position
        col = int((player_x - offset_x) // grid_size)
        row = int((player_y - offset_y) // grid_size)
        dist_from_center = np.sqrt((player_x - center_x) ** 2 + (player_y - center_y) ** 2)
        if 0 <= row < num_rows and 0 <= col < num_cols and dist_from_center <= radius:
            heatmap[row, col] += 1

    if np.max(heatmap) > 0:
        heatmap_normalized = heatmap / np.max(heatmap)
    else:
        heatmap_normalized = heatmap

    heatmap_normalized = np.fliplr(heatmap_normalized)

    x = np.linspace(offset_x, offset_x + room_diameter, num_cols)
    y = np.linspace(offset_y, offset_y + room_diameter, num_rows)
    X, Y = np.meshgrid(x, y)
    Z = heatmap_normalized

    theta = np.linspace(0, 2 * np.pi, 100)
    circle_x = center_x + radius * np.cos(theta)
    circle_y = center_y + radius * np.sin(theta)
    circle_z = np.zeros_like(circle_x)

    fig = go.Figure()

    fig.add_trace(go.Surface(z=Z, x=X, y=Y, colorscale='Hot', opacity=0.8))

    fig.add_trace(go.Scatter3d(
        x=circle_x,
        y=circle_y,
        z=circle_z,
        mode='lines',
        line=dict(color='blue', width=4),
        name='Room Boundary'
    ))

    num_concentric_circles = 3
    circle_radii = [radius * (i / (num_concentric_circles + 1)) for i in range(1, num_concentric_circles + 1)]

    for r in circle_radii:
        circle_x = center_x + r * np.cos(theta)
        circle_y = center_y + r * np.sin(theta)
        circle_z = np.zeros_like(circle_x)
        fig.add_trace(go.Scatter3d(
            x=circle_x,
            y=circle_y,
            z=circle_z,
            mode='lines',
            line=dict(color='green', width=2),
            name=f'Concentric Circle {r:.2f}'
        ))

    region_counts = [0] * 4
    total_points = len(player_positions)

    for position in player_positions:
        player_x, player_y, _ = position
        dist_from_center = np.sqrt((player_x - center_x) ** 2 + (player_y - center_y) ** 2)

        if dist_from_center <= circle_radii[0]:
            region_counts[0] += 1
        elif dist_from_center <= circle_radii[1]:
            region_counts[1] += 1
        elif dist_from_center <= circle_radii[2]:
            region_counts[2] += 1
        else:
            region_counts[3] += 1

    print("Percentage of points in each region:")
    for i, count in enumerate(region_counts):
        percentage = (count / total_points) * 100 if total_points > 0 else 0
        print(f"Region {i + 1}: {percentage:.2f}%")

    fig.update_layout(
        title=dict(text='Player Movement 3D Heatmap (Circular Room)', x=0.5),
        scene=dict(
            xaxis_title='Room Width (pixels)',
            yaxis_title='Room Height (pixels)',
            zaxis_title='Frequency',
            aspectratio=dict(x=1, y=1, z=0.5),
        ),
        autosize=True,
        width=800,
        height=800,
        margin=dict(l=50, r=50, b=50, t=90)
    )

    # Save the heatmap as an image (either PNG or JPG) in the same directory as the code
    # Define the directory
    save_dir = os.path.join(os.getcwd(), "3d_heatmaps")
    save_path = os.path.join(save_dir, f"{base_name}_3d.html")  # You can change ".png" to ".jpg" if you prefer
    pio.write_html(fig, save_path)

