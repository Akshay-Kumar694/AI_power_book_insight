import requests
from bs4 import BeautifulSoup
import pandas as pd

# Step 1: URL of IBPS Career Page
url = "https://www.ibps.in/recruitment-careers/"

# Step 2: Send GET request to fetch page content
response = requests.get(url)
response.raise_for_status()  # Raises error if the request failed

# Step 3: Parse HTML using BeautifulSoup
soup = BeautifulSoup(response.text, 'html.parser')

# Step 4: Extract job listings
jobs = []

# The IBPS site lists jobs inside divs with class "exam-name" or within tables
for job_section in soup.find_all('div', class_='exam-name'):
    title = job_section.text.strip()

    # Find parent section for more details
    parent = job_section.find_parent('div', class_='exam-content')

    # Extract publish/post date
    date_tag = parent.find('div', class_='exam-date')
    date = date_tag.text.strip() if date_tag else 'N/A'

    # Extract link to detailed job page
    link_tag = parent.find('a', href=True)
    link = link_tag['href'] if link_tag else 'N/A'
    if not link.startswith('http'):
        link = "https://www.ibps.in" + link

    # IBPS usually doesn’t list specific location, so we’ll note it as ‘India’
    location = "India"

    jobs.append({
        "Job Title": title,
        "Location": location,
        "Post/Publish Date": date,
        "Link": link
    })

# Step 5: Save results into CSV file
df = pd.DataFrame(jobs)
df.to_csv("ibps_job_listings.csv", index=False, encoding='utf-8-sig')

# Step 6: Print confirmation
print(f"✅ Successfully scraped {len(jobs)} job listings and saved to ibps_job_listings.csv")
