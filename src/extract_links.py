from selenium import webdriver
from selenium.webdriver.common.by import By
import json 

driver = webdriver.Chrome()
url = "https://www.dol.gov/agencies/eta/foreign-labor/performance"

X_PATH = "/html/body/div[1]/div/main/div[3]/div[2]/div/article/div/div/div[2]/div/div/div/div[1]/div[2]/div/div/div/div[5]"
driver.get(url)
container = driver.find_element(By.XPATH, X_PATH)
links = container.find_elements(By.TAG_NAME, "a")
links_dict = {}

for link in links:
    text = link.text
    href = link.get_attribute("href")
    links_dict[text] = href

# adding 2026 Q1 data to update
links_dict['LCA_Disclosure_Data_FY2026_Q1'] = 'https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/LCA_Disclosure_Data_FY2026_Q1.xlsx'
filename = '../data/file_paths.json'
with open(filename, "w") as f:
        json.dump(links_dict, f)

driver.quit()

