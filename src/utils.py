import google.auth
import gspread
# from google.auth.transport.requests import Request

SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly','https://www.googleapis.com/auth/drive.readonly']

def get_gspread_client():
    """ Authenticate using a service account. """

    creds, _ = google.auth.default(scopes=SCOPES)

    return gspread.authorize(creds)