####################################################################################
"""
Filename: excel.py

Author(s):
1.0 --> Atheeth Naik in 05/02/2025

History:
1.0 --> Initial version for writing the insights paramaters into excel file.

"""
####################################################################################



import openpyxl
import os

####################################################################################
# Excel Filename Init

FILE_NAME = "Insights.xlsx"

####################################################################################
# Function: update_excel_fileball
#
# Purpose:
# This function updates the Excel file with Ball's max speed, average speed, and
# total distance in columns B, C, and D, respectively.
#
# Returns:
# - None: The function modifies the Excel file directly without returning any value.
####################################################################################
def update_excel_fileball(BallMaxSpeed, BallAvgSpeed,BallTotalDist, file_name=FILE_NAME):

    # Get the file path of the Excel file
    file_path = os.path.join(os.getcwd(), file_name)

    try:
        # Open the existing workbook
        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active

        # Write the values in row 2, column B and C
        sheet[f"B{ROW_NUMBER}"] = BallMaxSpeed
        sheet[f"C{ROW_NUMBER}"] = BallAvgSpeed
        sheet[f"D{ROW_NUMBER}"] = BallTotalDist
        # Save the workbook
        workbook.save(file_path)

    except FileNotFoundError:
        print(f"Error: The file {file_name} was not found in the current directory.")
    except Exception as e:
        print(f"An error occurred: {e}")


####################################################################################
# Function: update_excel_fileplayer
#
# Purpose:
# This function updates the Excel file with Player's max speed, average speed, and
# total distance in columns E, F, and G, respectively.
#
# Returns:
# - None: The function modifies the Excel file directly without returning any value.
####################################################################################
def update_excel_fileplayer(PlayerMaxSpeed, PlayerAvgSpeed,PlayerTotalDist, file_name=FILE_NAME):

    # Get the file path of the Excel file
    file_path = os.path.join(os.getcwd(), file_name)

    try:
        # Open the existing workbook
        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active

        # Write the values in row 2, column B and C
        sheet[f"E{ROW_NUMBER}"] = PlayerMaxSpeed
        sheet[f"F{ROW_NUMBER}"] = PlayerAvgSpeed
        sheet[f"G{ROW_NUMBER}"] = PlayerTotalDist

        # Save the workbook
        workbook.save(file_path)

    except FileNotFoundError:
        print(f"Error: The file {file_name} was not found in the current directory.")
    except Exception as e:
        print(f"An error occurred: {e}")


####################################################################################
# Function: update_excel_zones
#
# Purpose:
# This function updates the Excel file with region-wise percentages and times based on
# the provided region percentages and total points.
#
# Returns:
# - None: The function modifies the Excel file directly without returning any value.
####################################################################################
def update_excel_zones(region_percentages,total_points, file_name=FILE_NAME):

    # Get the file path of the Excel file
    file_path = os.path.join(os.getcwd(), file_name)

    try:
        # Open the existing workbook
        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active

        # Calculate the total time in seconds
        total_time_seconds = total_points / 30.0  # Assuming FPS is 30

        # Calculate region-wise time in seconds
        region_times = [
            (percentage / 100) * total_time_seconds
            for percentage in region_percentages
        ]

        # Write the region percentages and times into the Excel sheet
        sheet[f"H{ROW_NUMBER}"] = region_percentages[0]
        sheet[f"I{ROW_NUMBER}"] = region_percentages[1]
        sheet[f"J{ROW_NUMBER}"] = region_percentages[2]
        sheet[f"K{ROW_NUMBER}"] = region_percentages[3]

        sheet[f"L{ROW_NUMBER}"] = region_times[0]
        sheet[f"M{ROW_NUMBER}"] = region_times[1]
        sheet[f"N{ROW_NUMBER}"] = region_times[2]
        sheet[f"O{ROW_NUMBER}"] = region_times[3]

        # Save the workbook
        workbook.save(file_path)

    except FileNotFoundError:
        print(f"Error: The file {file_name} was not found in the current directory.")
    except Exception as e:
        print(f"An error occurred: {e}")


####################################################################################
# Function: FileNameUpdate
#
# Purpose:
# This function updates the Excel file by writing only the filename (without path or
# extension) in column A at the specified row.
#
# Returns:
# - None: The function updates the Excel file directly without returning any value.
####################################################################################
def FileNameUpdate(FileName, file_name=FILE_NAME):

    file_path = os.path.join(os.getcwd(), file_name)

    # Extract only the filename (without extension)
    base_name = os.path.splitext(os.path.basename(FileName))[0]

    try:
        # Open the existing workbook
        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active

        # Write only the extracted filename (without extension)
        sheet[f"A{ROW_NUMBER}"] = base_name

        # Save the workbook
        workbook.save(file_path)

    except FileNotFoundError:
        print(f"Error: The file {file_name} was not found in the current directory.")
    except Exception as e:
        print(f"An error occurred: {e}")


####################################################################################
# Function: get_next_available_row
#
# Purpose:
# This function finds the next empty row in column A of the Excel sheet starting
# from row 2. It helps to insert new data without overwriting existing entries.
#
# Returns:
# - int: The row number where new data can be added (first empty row).
####################################################################################
def get_next_available_row(file_name=FILE_NAME):

    try:
        # Load the workbook and select the active sheet
        workbook = openpyxl.load_workbook(file_name)
        sheet = workbook.active

        # Start searching from row 2
        row_number = 2

        # Loop through column A to find the first empty cell
        while sheet[f"A{row_number}"].value is not None:
            row_number += 1

        return row_number

    except FileNotFoundError:
        print(f" Error: The file {file_name} was not found.")
        return 2  # Default to row 2 if file doesn't exist
    except Exception as e:
        print(f" An error occurred: {e}")
        return 2  # Default to row 2 in case of an error


####################################################################################
# Function: update_excel_headings
#
# Purpose:
# This function updates the given Excel file with column headings if not already present in Row 1.
# If the headers are missing, it writes the necessary column headings.
#
# Returns:
# - None: This function modifies the file in-place without returning any value.
####################################################################################
def update_excel_headings(file_name=FILE_NAME):

    try:
        # Open the workbook
        workbook = openpyxl.load_workbook(file_name)
        sheet = workbook.active

        # Check if the headers are already present (row 1)
        if sheet["A1"].value is None:
            # Write the headers
            sheet["A1"] = "File Name"
            sheet["B1"] = "BallMaxSpeed"
            sheet["C1"] = "BallAvgSpeed"
            sheet["D1"] = "BallTotalDist"
            sheet["E1"] = "PlayerMaxSpeed"
            sheet["F1"] = "PlayerAvgSpeed"
            sheet["G1"] = "PlayerTotalDist"
            sheet["H1"] = "region_percentages[0] - center"
            sheet["I1"] = "region_percentages[1]"
            sheet["J1"] = "region_percentages[2]"
            sheet["K1"] = "region_percentages[3] - Outermost region"
            sheet["L1"] = "region_times[0] - center"
            sheet["M1"] = "region_times[1]"
            sheet["N1"] = "region_times[2]"
            sheet["O1"] = "region_times[3] - Outermost region"

            # Save the workbook after updating the headers
            workbook.save(file_name)
            print(" Column headings have been added.")
        else:
            print(" The headers are already present. No update needed.")

    except FileNotFoundError:
        print(f" Error: The file {file_name} was not found.")
    except Exception as e:
        print(f" An error occurred: {e}")


####################################################################################
# Function Call

# Ensure the headings are added to the sheet before proceeding with other updates
update_excel_headings()

# Dynamically take the row number ( whichever line is empty )
ROW_NUMBER = get_next_available_row()

####################################################################################