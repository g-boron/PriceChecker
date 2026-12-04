import logging

from playwright.sync_api import (
  sync_playwright, TimeoutError as PlaywrightTimeoutError
)

logger = logging.getLogger("script.job")


def scrape_page(
  product_name: str, url: str, selector: str, shop_url: str
) -> float:
  logger.info(f"Product: {product_name}, url: {url}, shop_url: {shop_url}")
  with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(
      viewport={"width": 1366, "height": 760},
      locale="pl-PL",
      timezone_id="Europe/Warsaw"
    )
    page = context.new_page()
    try:
      page.goto(url, wait_until="domcontentloaded", timeout=20000)
      page.wait_for_timeout(1500)
      items = page.locator(selector=selector).all()
      page.screenshot(path="debug.png", full_page=True)
      logger.info(len(items))
      price = None
      for item in items:
        if shop_url == item.get_attribute("data-shopurl"):
          price = float(item.get_attribute("data-price"))
          break
      logger.info(f"Found price: {price}")
    except PlaywrightTimeoutError:
      logger.error(f"Page title during error: {page.title()}")
      logger.error(f"Current url: {page.url}")
      page.screenshot(path="debug.png", full_page=True)
      raise
    finally:
      browser.close()

  return price
