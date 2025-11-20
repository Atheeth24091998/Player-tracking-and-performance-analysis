####################################################################################
"""
Filename: player_heatmap_twod.py

Author(s):
1.0 --> Atheeth Naik in 05/02/2025

History:
1.0 --> Initial version for generating player 2D heatmap for position

"""
####################################################################################
# Import required librariers
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from matplotlib import pyplot as plt
from excel import update_excel_zones
import os

####################################################################################
# Function: generate_heatmap
#
# Purpose:
# This function generates a 2D heatmap of player movement within a circular room.
# It overlays four concentric circular regions to analyze movement density.
#
# Returns:
# - None: The function performs visualization and saves the results without returning a value.
####################################################################################
def generate_heatmap(player_positions,frame_count,file_name):

    # Extract only the filename (without extension)
    base_name = os.path.splitext(os.path.basename(file_name))[0]

    most_common_radius = 182

    most_common_circle_x = 208

    most_common_circle_y = 188

    center_x, center_y = most_common_circle_x, most_common_circle_y
    radius = most_common_radius

    # Initialize heatmap grid
    grid_size = 5  # Grid size in pixels
    room_diameter = 2 * radius
    num_cols = int(room_diameter // grid_size)
    num_rows = int(room_diameter // grid_size)

    heatmap = np.zeros((num_rows, num_cols), dtype=np.float32)
    offset_x = center_x - radius
    offset_y = center_y - radius

    # Populate heatmap with player positions
    for position in player_positions:
        player_x, player_y, _ = position
        col = int((player_x - offset_x) // grid_size)
        row = int((player_y - offset_y) // grid_size)
        dist_from_center = np.sqrt((player_x - center_x) ** 2 + (player_y - center_y) ** 2)
        if 0 <= row < num_rows and 0 <= col < num_cols and dist_from_center <= radius:
            heatmap[row, col] += 1

    # Normalize the heatmap
    if np.max(heatmap) > 0:
        heatmap_normalized = heatmap / np.max(heatmap)
    else:
        heatmap_normalized = heatmap

    heatmap_normalized = np.flipud(heatmap_normalized)

    # Concentric circle regions for overlay (including outermost region)
    num_concentric_circles = 4  # Now we have 4 regions
    circle_radii = [radius * (i / num_concentric_circles) for i in range(1, num_concentric_circles + 1)]

    # Define a custom colormap: white background, black to yellow to red for intensity
    custom_cmap = LinearSegmentedColormap.from_list("custom_cmap", ["white", "black", "yellow", "red"])

    # Plot with the custom colormap
    plt.figure(figsize=(10, 10))
    plt.imshow(
        heatmap_normalized,
        cmap=custom_cmap,  # Use the custom colormap
        origin="lower",
        extent=[offset_x, offset_x + room_diameter, offset_y, offset_y + room_diameter],
        vmin=0  # Ensure that zero values are mapped to the lowest color (white)
    )
    plt.colorbar(label="Normalized Frequency")

    # Draw the concentric circles
    theta = np.linspace(0, 2 * np.pi, 500)
    for i, r in enumerate(circle_radii):
        circle_x = center_x + r * np.cos(theta)
        circle_y = center_y + r * np.sin(theta)
        plt.plot(circle_x, circle_y, linestyle='--', linewidth=2, label=f'Circle {i + 1} (r={r:.1f})')

    # Outer boundary for the fourth region
    outer_boundary_x = center_x + radius * np.cos(theta)
    outer_boundary_y = center_y + radius * np.sin(theta)
    plt.plot(outer_boundary_x, outer_boundary_y, color='blue', linewidth=2, label=f'Outer Boundary (r={radius:.1f})')

    plt.title("2D Heatmap of Player Movement with Four Regions")
    plt.xlabel("X Position (pixels)")
    plt.ylabel("Y Position (pixels)")
    plt.legend(loc='upper right')

    # Calculate region percentages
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

    # Calculate percentages for each region
    region_percentages = [
        (count / total_points) * 100 if total_points > 0 else 0
        for count in region_counts
    ]

    # Print the region percentages
    print("\nRegion Percentages:")
    for i in range(len(region_percentages)):
        print(f"Region {i + 1}: {region_percentages[i]:.2f}%")

    update_excel_zones(region_percentages, frame_count)

    # Adjust layout to fit the table below the plot
    plt.tight_layout()

    # Save the heatmap as an image (either PNG or JPG) in the same directory as the code
    save_dir = os.path.join(os.getcwd(), "2d_heatmaps")
    save_path = os.path.join(save_dir, f"{base_name}_2d.png")  # You can change ".png" to ".jpg" if you prefer
    plt.savefig(save_path, dpi=300)  # Save the heatmap as an image


