# backend/apps/scraper/spider.py
import logging
import re
import time

logger = logging.getLogger(__name__)

RATING_MAP = {"One": 1.0, "Two": 2.0, "Three": 3.0, "Four": 4.0, "Five": 5.0}


class BookSpider:

    def __init__(self, headless: bool = True):
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.support.ui import WebDriverWait
        from webdriver_manager.chrome import ChromeDriverManager

        options = Options()
        if headless:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument('--user-agent=Mozilla/5.0 (compatible; BookSpider/1.0)')

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options,
        )
        self.wait = WebDriverWait(self.driver, 10)
        self.base_url = "https://books.toscrape.com"
        self.catalogue_url = "https://books.toscrape.com/catalogue"
        self.logger = logger

    def _get_page(self, url: str) -> None:
        from selenium.common.exceptions import WebDriverException

        try:
            self.driver.get(url)
        except WebDriverException as exc:
            raise RuntimeError(f"Failed to load page: {url}") from exc

    def _parse_rating(self, rating_class: str) -> float:
        for word in rating_class.split():
            if word in RATING_MAP:
                return RATING_MAP[word]
        return 0.0

    def _parse_price(self, price_str: str) -> float | None:
        try:
            cleaned = re.sub(r'[£$€\s]', '', price_str)
            return float(cleaned)
        except (ValueError, TypeError):
            return None

    def _get_listing_urls(self, page_number: int) -> list[dict]:
        from selenium.common.exceptions import NoSuchElementException
        from selenium.webdriver.common.by import By

        url = f"{self.catalogue_url}/page-{page_number}.html"
        self._get_page(url)

        articles = self.driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
        results = []

        for article in articles:
            try:
                link_el = article.find_element(By.CSS_SELECTOR, "h3 > a")
                title = link_el.get_attribute("title")
                book_url = link_el.get_attribute("href")
                rating_class = article.find_element(
                    By.CSS_SELECTOR, "p.star-rating"
                ).get_attribute("class")
                price_str = article.find_element(
                    By.CSS_SELECTOR, "p.price_color"
                ).text
                cover_src = article.find_element(
                    By.CSS_SELECTOR, "div.image_container img"
                ).get_attribute("src")

                results.append({
                    "title": title,
                    "book_url": book_url,
                    "rating_class": rating_class,
                    "price_str": price_str,
                    "cover_src": cover_src,
                })
            except NoSuchElementException:
                self.logger.warning(
                    "Skipping article on page %d due to missing element", page_number
                )
                continue

        return results

    def _get_book_detail(self, book_url: str) -> dict:
        from selenium.common.exceptions import NoSuchElementException, TimeoutException
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC

        try:
            self._get_page(book_url)

            try:
                self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.product_main h1"))
                )
            except TimeoutException:
                self.logger.warning("Timeout waiting for page to load: %s", book_url)
                return {}

            title = self.driver.find_element(
                By.CSS_SELECTOR, "div.product_main h1"
            ).text

            price_str = self.driver.find_element(
                By.CSS_SELECTOR, "p.price_color"
            ).text

            rating_class = self.driver.find_element(
                By.CSS_SELECTOR, "p.star-rating"
            ).get_attribute("class")

            desc_elements = self.driver.find_elements(
                By.CSS_SELECTOR, "#product_description ~ p"
            )
            description = desc_elements[0].text if desc_elements else ""

            try:
                genre = self.driver.find_element(
                    By.CSS_SELECTOR, "ul.breadcrumb li:nth-child(3) a"
                ).text
            except NoSuchElementException:
                genre = ""

            num_reviews = 0
            rows = self.driver.find_elements(By.CSS_SELECTOR, "table.table-striped tr")
            for row in rows:
                try:
                    th = row.find_element(By.TAG_NAME, "th").text
                    if th == "Number of reviews":
                        td = row.find_element(By.TAG_NAME, "td").text
                        num_reviews = int(td)
                        break
                except Exception:
                    continue

            try:
                cover_src = self.driver.find_element(
                    By.CSS_SELECTOR, "div.item.active img"
                ).get_attribute("src")
            except NoSuchElementException:
                try:
                    cover_src = self.driver.find_element(
                        By.CSS_SELECTOR, "div.carousel-inner img"
                    ).get_attribute("src")
                except NoSuchElementException:
                    cover_src = ""

            return {
                "title": title,
                "price_str": price_str,
                "rating_class": rating_class,
                "description": description,
                "genre": genre,
                "num_reviews": num_reviews,
                "cover_src": cover_src,
            }
        except Exception as exc:
            self.logger.warning("Failed to fetch detail for %s: %s", book_url, exc)
            return {}

    def scrape(self, max_pages: int = 10) -> list[dict]:
        results = []

        for page_number in range(1, max_pages + 1):
            page_books_raw = self._get_listing_urls(page_number)

            if not page_books_raw:
                self.logger.info(
                    "No books found on page %d, stopping pagination", page_number
                )
                break

            page_books = []
            for book in page_books_raw:
                book_url = book["book_url"]
                if "catalogue/catalogue/" in book_url:
                    book_url = book_url.replace("catalogue/catalogue/", "catalogue/")
                detail = self._get_book_detail(book_url)
                book["book_url"] = book_url
                merged = {**book, **detail}
                page_books.append(merged)
                time.sleep(0.5)

            results.extend(page_books)
            self.logger.info("Scraped page %d: %d books", page_number, len(page_books))

        return results

    def quit(self):
        try:
            self.driver.quit()
        except Exception:
            self.logger.warning("Failed to quit WebDriver cleanly")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.quit()