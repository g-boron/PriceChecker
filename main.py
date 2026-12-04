import logging

from dotenv import load_dotenv

from modules.helpers import read_config
from modules.scraper import scrape_page
from modules.alerting import get_products_to_alert, alert_products

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("script.main")
load_dotenv()


def main() -> None:
  logger.info("Script start")
  config = read_config()

  scrapped_values = []
  for page in config["pages"]:
    price = scrape_page(
      page["product_name"], page["url"], page["selector"], page["shop_url"]
    )
    scrapped_values.append({
      "product_name": page["product_name"],
      "price": price,
      "url": page["url"],
      "alert_threshold": page["alert_threshold"]
    })
  products_to_alert = get_products_to_alert(scrapped_values)
  alert_products(products_to_alert)
  logger.info("Script end")


if __name__ == "__main__":
  main()




