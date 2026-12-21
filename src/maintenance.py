from src.utils import get_gspread_client
from datetime import datetime
from gspread_formatting import get_conditional_format_rules
import pandas as pd 

def sheet_to_df(sheet):
    """Convert a Google worksheet into a pandas DataFrame."""
    data = sheet.get_all_records()
    return pd.DataFrame(data)


def get_maintenance_df(sheet_name):
    """Retrieve maintenance spreadsheet data as a DataFrame."""
    client = get_gspread_client()
    sheet = client.open(sheet_name).sheet2

    df = sheet_to_df(sheet)
    return df


def analyse_maintenance(df):
    """Analyse maintenance tasks and return relevant task lists."""

    today = pd.Timestamp.today().normalize()

    date_columns = df.columns[2:7]
    for col in date_columns:
        
        df[col] = pd.to_datetime(df[col], format="%d/%m/%y", errors='coerce')  # Convert to datetime, coerce errors to NaT

        # df[f"Days since {col}"] = (today - df[col]).dt.days
        df[f"Days until {col} needed"] = 31 * df["FREQUENCY (m)"]- (today - df[col]).dt.days

    overdue = []
    next_2_weeks = []
    next_month = []
    

    print(df)
    print(f"Today is: {today}")
    i = 0
    while df.iat[i,1] != "":
        for j in range(2,7): # values 2 to 6
            task = df.iat[i,1]
            flat = df.columns[j]
            counter = df.iat[i,j+7]  # Adjusted index for "Days until {col} needed" columns
            tools = df.iat[i,8]
            current = {
                "task": task,
                "flat": flat,
                "days_until": counter,
                "tools": tools
            }

            if counter < 0:
                overdue.append(current)

            elif counter < 14:
                next_2_weeks.append(current)

            elif counter < 31:
                next_month.append(current)
            else:
                pass
        i += 1



    sorted_tasks = [overdue, next_2_weeks, next_month]
    return sorted_tasks  

def group_tasks_by_flat(tasks):
    grouped = {}
    for item in tasks:
        flat = item['flat']
        if flat not in grouped:
            grouped[flat] = {
                "tasks": [],
                "tools": []           
                }

        grouped[flat]["tasks"].append(item['task'])

        if item["tools"] and item["tools"] not in grouped[flat]["tools"]:
            grouped[flat]["tools"].append(item["tools"])

    return grouped

def format_tasks(tasks):
    grouped = group_tasks_by_flat(tasks)
    formatted = []
    for flat, details in grouped.items():
        task_list = ", ".join(details["tasks"])
        tools_list = ", ".join(details["tools"]) if details["tools"] else "None"
        formatted.append(f"{flat}: {task_list} | Tools: {tools_list}")
    return "\n".join(formatted)


def prepare_mnt_email(sorted_tasks):
    overdue, next_2_weeks, next_month = sorted_tasks

    body = (
        "MAINTENANCE TASKS:"
        + "\n\n"
        + "Here are the tasks that need doing now:\n\n"
        + format_tasks(overdue)
        + "\n\nHere  are the tasks that need doing in the next 2 weeks:\n\n"
        + format_tasks(next_2_weeks)
        + "\n\nAnd in the next month:"
        + format_tasks(next_month)
        + "\n\nPlease update dates once done in the spreadsheet:\n" 
        # + os.getenv('SHEET_URL')

    )
    return body

def get_mnt_email():
    df = get_maintenance_df(os.getenv('SHEET_NAME'))
    sorted_tasks = analyse_maintenance(df)
    return prepare_mnt_email(sorted_tasks)


def get_test_df():
    data = [
        {
            "Column 1": "APPLIANCES",
            "Column 2": "Kettle",
            "Basement": "",
            "Ground Floor": "18/12/26",
            "1st Floor": "18/12/26",
            "2nd Floor": "08/10/26",
            "3rd Floor": "18/12/26",
            "FREQUENCY (m)": 3,
            "Tools Needed": "descaler"
        },
        {
            "Column 1": "",
            "Column 2": "Toaster",
            "Basement": "",
            "Ground Floor": "02/11/26",
            "1st Floor": "02/11/26",
            "2nd Floor": "08/10/26",
            "3rd Floor": "19/10/26",
            "FREQUENCY (m)": 6,
            "Tools Needed": ""
        },
        {
            "Column 1": "",
            "Column 2": "",
            "Basement": "",
            "Ground Floor": "02/11/26",
            "1st Floor": "02/11/26",
            "2nd Floor": "08/10/26",
            "3rd Floor": "19/10/26",
            "FREQUENCY (m)": 6,
            "Tools Needed": "surface spray"
        }
    ]

    return pd.DataFrame(data)

if __name__ == "__main__":
    df = get_test_df()
    sorted_tasks = analyse_maintenance(df)
    prepare_mnt_email(sorted_tasks)