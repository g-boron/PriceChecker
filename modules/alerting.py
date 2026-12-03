import logging
import os
import smtplib
from email.message import EmailMessage

logger = logging.getLogger("script.alerting")


def get_products_to_alert(products: list) -> list:
  products_to_alert = []
  for product in products:
    if product["price"] < product["alert_threshold"]:
      products_to_alert.append(product)
  logger.info(f"Product(s) to alert: ({len(products_to_alert)})")
  return products_to_alert


def alert_products(products: list) -> None:
  logger.info("Sending email alert...")
  for product in products:
    msg = EmailMessage()
    msg["Subject"] = f"Spadek ceny produktu: {product['product_name']} ({product['price']} PLN)"
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = os.environ["ALERT_EMAIL"]
    msg.set_content(
      f"Cena produktu spadła poniżej progu!\n\n"
      f"Produkt: {product['product_name']}\n"
      f"Aktualna cena: {product['price']} PLN\n"
      f"Ustawiony próg: {product['alert_threshold']} PLN\n"
      f"Link: {product['url']}"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
      smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
      smtp.send_message(msg)
    logger.info("Alert sent!")
