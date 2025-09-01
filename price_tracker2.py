import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import smtplib

# --------- CONFIGURATION ---------
URL = "https://www.flipkart.com/apple-iphone-15-blue-128-gb/p/itm10d11dc143dc7"   # Flipkart product link daalo
TARGET_PRICE = 65000   # target price set karo
EMAIL = "youremail@gmail.com"  # apna email
PASSWORD = "your-app-password"  # Gmail App Password
RECEIVER = "receiveremail@gmail.com"  # jisko email bhejna hai

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36"
}

# --------- FUNCTION: Extract Product Data ---------
def check_price():
    page = requests.get(URL, headers=headers)
    soup = BeautifulSoup(page.content, "html.parser")

    # Product Title
    title_tag = soup.find("span", {"class": "B_NuCI"})
    title = title_tag.get_text().strip() if title_tag else "Title Not Found"

    # Product Price
    price_tag = soup.find("div", {"class": "_30jeq3 _16Jk6d"})
    if price_tag:
        price = price_tag.get_text().strip()
        price = price.replace("₹", "").replace(",", "").strip()
        price = int(price)
    else:
        print("❌ Price not found")
        return None, title

    # Current Date & Time
    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Save data in CSV
    data = {"Date": [today], "Title": [title], "Price": [price]}
    df = pd.DataFrame(data)
    df.to_csv("flipkart_price_tracker.csv", mode="a", header=False, index=False)

    print(f"{today} - {title} - ₹{price}")
    return price, title

# --------- FUNCTION: Send Email ---------
def send_mail(product_title, current_price):
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.ehlo()
    server.starttls()
    server.login(EMAIL, PASSWORD)

    subject = "🎉 Flipkart Price Dropped! Hurry Up!"
    body = f"Good news!\n\nThe price of '{product_title}' has dropped to ₹{current_price}.\nCheck the link: {URL}"

    msg = f"Subject: {subject}\n\n{body}"

    server.sendmail(EMAIL, RECEIVER, msg)
    print("📧 Email alert sent successfully!")
    server.quit()

# --------- MAIN PROGRAM ---------
if __name__ == "__main__":
    current_price, product_title = check_price()

    if current_price and current_price < TARGET_PRICE:
        print("🎉 Price dropped! Sending email...")
        send_mail(product_title, current_price)
    else:
        print("😢 Price is still high. Wait for a drop.")