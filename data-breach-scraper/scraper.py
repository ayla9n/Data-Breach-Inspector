from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from time import sleep
import csv


driver = webdriver.Chrome(
    service=ChromeService(ChromeDriverManager().install()))

data = []

try:
    driver.get("https://haveibeenpwned.com/PwnedWebsites")
    sleep(2)

    body = driver.find_element(By.CSS_SELECTOR, 'body')

    if body:
        rows = body.find_elements(By.CSS_SELECTOR, 'table tbody tr')

        for row in rows:

            cols = row.find_elements(By.CSS_SELECTOR, 'td')

            try:
                breach_name = cols[0].text.strip() if len(cols) > 0 else ""
                pwn_count   = cols[1].text.strip() if len(cols) > 1 else ""
                hibp_date   = cols[2].text.strip() if len(cols) > 2 else ""
                breach_date = cols[3].text.strip() if len(cols) > 3 else ""
            except Exception as e:
                print(f"Skipping row due to error: {type(e).__name__} {e}")
                continue


            
            row_id = row.get_attribute("id")
            breach_url = f"https://haveibeenpwned.com/Breach/{row_id}" if row_id else ""

            description      = ""
            compromised_data = ""

            if breach_url != "":
                try:
                    driver.get(breach_url)
                    sleep(1)

                    # What Happened description
                    desc_els = driver.find_elements(
                        By.CSS_SELECTOR, 'section.breach-details div.card-body p'
                    )
                    if desc_els:
                        description = desc_els[0].text.strip()

                    # Compromised Data spans
                    data_items = driver.find_elements(
                        By.CSS_SELECTOR, 'section.breach-details span'
                    )
                    #removes sponsered value 
                    if data_items:
                        compromised_data = ", ".join(
                            [i.text.strip() for i in data_items 
                            if i.text.strip() and i.text.strip().lower() != "sponsored"]  
    )
            
                except Exception as e:
                    print(f"Could not scrape {breach_name}: {type(e).__name__} {e}")

                driver.back()
                sleep(1)

            data.append({
                "breach_name": breach_name,
                "pwn_count": pwn_count,
                "hibp_date": hibp_date,
                "breach_date": breach_date,
                "compromised_data": compromised_data,
                "description": description
            })

except Exception as e:
    print(f"An exception occurred: {type(e).__name__} {e}")

finally:
    driver.quit()

if data:
    with open("./data/raw_data_breaches.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} rows to csv")
else:
    print("No data was collected")