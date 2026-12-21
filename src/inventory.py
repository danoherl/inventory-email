#!/opt/anaconda3/bin/python

import os
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
from src.utils import get_gspread_client
load_dotenv()

def get_links_from_sheet(sheet_name):
    """Retrieve two lists of stock from the inventory spreadsheet."""
    client = get_gspread_client()
    sheet = client.open(sheet_name).worksheet("INVENTORY")
    items_to_order = []
    wholesale_list = []

    names, sellers, links, quantities = (
    sheet.col_values(2),
    sheet.col_values(3),
    sheet.col_values(4),
    sheet.col_values(5)
)
    for i in range(1, len(quantities)):
        if quantities[i].strip().isdigit() and int(quantities[i]) > 0:
            if sellers[i] == "WHOLESALE":
                wholesale_list.append(quantities[i] + " of " + names[i])
            else:
                items_to_order.append(quantities[i] + " of " + names[i]
                                    + ", link: " + links[i])
            
    return items_to_order, wholesale_list

def prepare_inv_email():
    items_to_order, wholesale_list = get_links_from_sheet(os.getenv('SHEET_NAME'))

    body = (
        "Here are the links to buy the items needed:\n\n"
        + "\n".join(items_to_order)
        + "\n\nAnd here is a shopping list for the wholesaler:\n\n"
        + "\n".join(wholesale_list)
        + "\n\nPlease update values once ordered in the spreadsheet:\n" 
        + os.getenv('SHEET_URL')

    )
    return body