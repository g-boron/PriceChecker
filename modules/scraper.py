import logging
import random

from playwright.sync_api import (
  sync_playwright, TimeoutError as PlaywrightTimeoutError
)

logger = logging.getLogger("script.job")


def scrape_page(
  product_name: str, url: str, selector: str, shop_url: str
) -> float:
  logger.info(f"Product: {product_name}, url: {url}, shop_url: {shop_url}")
  import requests
  from bs4 import BeautifulSoup
  response = requests.get(url)
  logger.info(response.text[:3000])
  soup = BeautifulSoup(response.text, "html.parser")
  elements = soup.select(selector)
  logger.info(soup.title.get_text())
  logger.info(len(elements))
  for element in elements:
    shop = element["data-shopurl"]
    logger.info(shop)
    if shop == shop_url:
      price = element["data-price"]
      break
  logger.info(price)
  raise
  with sync_playwright() as p:
    browser = p.chromium.launch(
      headless=False,
      args=[
        "--disable-blink-features=AutomationControlled",
        "--no-sandbox",
        "--disable-dev-shm-usage",
      ]
    )
    context = browser.new_context(
      viewport={"width": 1366, "height": 760},
      locale="pl-PL",
      timezone_id="Europe/Warsaw",
      user_agent=(
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
      ),
      extra_http_headers={
        "Accept-Language": "pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7",
      },
    )
    context.add_init_script(
      "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )
    page = context.new_page()
    try:
      page.wait_for_timeout(random.randint(800, 2200))
      page.goto(url, wait_until="domcontentloaded", timeout=20000)
      page.mouse.wheel(0, random.randint(300, 600))

      page.locator(selector).first.wait_for(state="attached", timeout=15000)
      page.wait_for_timeout(random.randint(500, 1200))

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
      context.close()
      browser.close()

  return price
