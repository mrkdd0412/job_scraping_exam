from playwright.sync_api import sync_playwright
import time
import csv
from datetime import datetime
from .util import util

class Linkedin:
    def __init__(self):
        self.browser = None
        self.playwright = None

    def _initialize(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)

    def _getJobCount(self, page):
        job_elements = page.query_selector_all('ul[class="jobs-search__results-list"] li')
        return len(job_elements)

    def _findAllJobsByScrolling(self, page):
        prevJobCount = self._getJobCount(page)
        currentJobCount = 0
        scrollStep = 700 # Scroll 100px at a time
        initialHeight = page.evaluate('document.body.scrollHeight')
        currentScrollHeight = 0

        while True:
            page.evaluate(f'window.scrollBy(0, {scrollStep})')
            currentScrollHeight += scrollStep
            page.wait_for_timeout(2000)

            try:
                seeMoreJobsButton = page.query_selector('button[aria-label="See more jobs"]')
                if seeMoreJobsButton and seeMoreJobsButton.is_visible():
                    seeMoreJobsButton.click(timeout=1000)
                    page.wait_for_timeout(2000)
            except Exception as e:
                print(f"Could not click see more jobs button: {e}")

            currentJobCount = self._getJobCount(page)
            if(currentJobCount == prevJobCount and currentScrollHeight > initialHeight):
                break

            prevJobCount = currentJobCount
            initialHeight = page.evaluate('document.body.scrollHeight')
            print(f"Initial Height: {initialHeight}")
            print(f"Current Scroll Height: {currentScrollHeight}")

    def _saveJobAsCSV(self, company_name, company_url, job_title, externalApplyUrl):
        with open('jobs.csv', 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), company_name, company_url, job_title, externalApplyUrl])

    def _filterAndSaveJobs(self, page, target_job_title):
        # Get specific elements
        job_count = 0
        job_elements = page.query_selector_all('ul[class="jobs-search__results-list"] li')
        for job_element in job_elements:
            try:
                company_name = job_element.query_selector('h4[class="base-search-card__subtitle"] a').text_content()
                company_url = job_element.query_selector('h4[class="base-search-card__subtitle"] a').get_attribute('href')
                job_title = job_element.query_selector('h3[class="base-search-card__title"]').text_content()
            except Exception as e:
                print(f"Could not get company name or job title: {e}")
                continue

            if util.isCompanyBlacklisted(company_name) or not util.isSimilarJobFuzzy(job_title, target_job_title):
                continue

            job_count += 1
            job_element.click(timeout=1000)
            page.wait_for_timeout(3000)
            
            applyUrlEl = page.query_selector('code#applyUrl')

            if applyUrlEl:
                rawContent = applyUrlEl.inner_html()
                externalApplyUrl = rawContent.strip('<!-"').strip('-->"').strip()
                print("--------------------------------")
                print(f"Company Name: {company_name.strip()}")
                print(f"Company URL: {company_url}")
                print(f"Job Title: {job_title.strip()}")
                print(f"Apply URL: {externalApplyUrl}")
                print("--------------------------------")
                self._saveJobAsCSV(company_name, company_url, job_title, externalApplyUrl)

        print(f"Found {job_count} jobs")

    def scrapeExternalJobs(self, target_job_title):
        try:
            self._initialize()

            page = self.browser.new_page()
            page.goto("https://www.linkedin.com/jobs/search?keywords=Frontend%2BDeveloper&location=United%2BStates&geoId=103644278&f_TPR=r86400&f_JT=F%2CP%2CC&f_WT=2&currentJobId=4294324974&position=2&pageNum=0")

             # Try to close sign in modal if it exists (with error handling)
            try:
                sign_in_modal = page.query_selector('div[id="base-contextual-sign-in-modal"] button[aria-label="Dismiss"]')
                if sign_in_modal:
                    sign_in_modal.click()
                    print("Closed sign-in modal")
                    # time.sleep(2)
            except Exception as e:
                print(f"Could not close modal: {e}")

            # Find all jobs by scrolling
            self._findAllJobsByScrolling(page)

            self._filterAndSaveJobs(page, target_job_title)
            
        finally:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()

linkedin = Linkedin()