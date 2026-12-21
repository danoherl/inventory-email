#!/opt/anaconda3/bin/python

import os
import gspread
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
load_dotenv()
import logging

import google.auth
from google.auth.transport.requests import Request

# from src.utils import get_gspread_client
from src.inventory import prepare_inv_email
from src.maintenance import get_mnt_email

logger = logging.getLogger()

def send_email(recipient):
    """Send the email with stock needs and maintenance."""
    sender = os.getenv('SENDER')
    password = os.getenv('APP_PASSWORD') 

    subject = f"Weekly Inventory and Maintenance Update"

    inv_body = prepare_inv_email()
    mnt_body = get_mnt_email()
    body = (
        inv_body
        + "\n\n"
        + "=" * 40
        + "\n\n"
        + mnt_body
    )
    if inv_body is None and mnt_body is None:
        logger.info("Nothing this week, script skipped.")
        pass
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = recipient

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender, password)
        server.send_message(msg)

if __name__ == "__main__":
    send_email(os.getenv('RECIPIENT'))
    
