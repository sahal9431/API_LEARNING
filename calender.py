from datetime import datetime
from playwright.sync_api import Page

def select_date(page: Page, target_date: str):
    """
    target_date format : DD-MM-YYYY
    Example: 25-12-2026
    """

    # Convert user input to datetime
    target = datetime.strptime(target_date, "%d-%m-%Y")

    # Open calendar
    page.locator("#onwardCal").click()

    while True:

        # Read displayed month and year
        # Example: "July 2026"
        displayed_text = page.locator("//div[contains(@class,'DayNavigator__IconBlock')]//following-sibling::div").text_content().strip()

        # Convert displayed month to datetime
        displayed = datetime.strptime(displayed_text, "%B %Y")

        # Compare only Month & Year
        target_month = datetime(target.year, target.month, 1)
        displayed_month = datetime(displayed.year, displayed.month, 1)

        # Target month found
        if target_month == displayed_month:
            break

        # Target is after displayed month
        elif target_month > displayed_month:
            page.locator("//i[contains(@class,'right')]").click()

        # Target is before displayed month
        else:
            page.locator("//i[contains(@class,'left')]").click()

    # Select the required day
    page.locator(f"//span[text()='{target.day}']").click()