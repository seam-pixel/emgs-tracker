import json
import os
import re
import time
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

SHEET_NAME = "emgs tracker"
TAB_NAME = "Sheet1"

def get_sheet():
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    creds_json = os.environ.get("GOOGLE_CREDENTIALS")
    if creds_json:
        creds_dict = json.loads(creds_json)
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    else:
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)
    return client.open(SHEET_NAME).worksheet(TAB_NAME)

def main():
    sheet = get_sheet()
    rows = sheet.get_all_values()
    if len(rows) > 0 and (len(rows[0]) < 9 or rows[0][8].strip() == ""):
        sheet.update_cell(1, 9, "LAST UPDATE DATE")

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 15)

    for i in range(1, len(rows)):
        row_num = i + 1
        passport = rows[i][2].strip() if len(rows[i]) > 2 else ""
        nationality = rows[i][5].strip() if len(rows[i]) > 5 else ""
        current_emgs = rows[i][6].strip() if len(rows[i]) > 6 else ""
        current_status = rows[i][7].strip() if len(rows[i]) > 7 else ""

        if nationality.upper() == "BGD":
            nationality = "Bangladesh"

        if not passport or not nationality:
            continue
        if "100" in current_emgs and current_status and current_status != "Check Manually":
            continue

        try:
            driver.get("https://visa.educationmalaysia.gov.my/emgs/application/searchForm/")
            pass_input = wait.until(EC.presence_of_element_located((By.ID, "
