import logging

from playwright.sync_api import (
  sync_playwright, TimeoutError as PlaywrightTimeoutError
)

logger = logging.getLogger("script.job")


def scrape_page(product_name: str, url: str, selector: str) -> float:
  logger.info(f"Product: {product_name}, url: {url}")
  with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(
      viewport={"width": 1366, "height": 760},
      locale="pl-PL",
      timezone_id="Europe/Warsaw",
      user_agent=(
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
      )
    )
    page = context.new_page()
    try:
      page.goto(url, wait_until="domcontentloaded", timeout=20000)
      page.wait_for_timeout(1500)
      locator = page.locator(selector=selector).first
      locator.wait_for(state="attached", timeout=10000)
      price = float(locator.inner_text())
      logger.info(f"Found price: {price}")
    except PlaywrightTimeoutError:
      logger.error(f"Page title during error: {page.title()}")
      logger.error(f"Current url: {page.url}")
      page.screenshot(path="debug.png", full_page=True)
      raise
    finally:
      browser.close()

  return price
