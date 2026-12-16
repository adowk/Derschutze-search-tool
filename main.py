# project todo list:
# 0: look at products.json in the browser to learn its shape. # DONE
# 1: download one page and print the first title and the product count. # DONE
# 2: download every page (loop until a page comes back empty). # DONE
# 3: for one product, print each variant's size and whether it's in stock. # DONE
# 4: keep only products that have one of my sizes in stock. # DONE
# 5: sort products into tops and bottoms using words in the title. # DONE
# 6: print the results to the terminal. # DONE
# 7: save the results as an HTML page with pictures and links. # DONE
# 8: show the price of the size that's in stock, not just the first variant. # DONE
# 9: make the image link work even if it has no "?" in it. # DONE

# Upgrades, People, Upgrades
# 10: handle products with no images. # DONE
# 11: make titles safe for HTML. # DONE
# 12: add a timeout to the requests and a short pause between pages. # MAYBE?
# 16: put the card-building in one function so tops and pants share it.
# 17: support several sizes (e.g. large for tops, 32 for pants) and show the matched size.
# 18: show counts in the headings, e.g. "Tops (67)".
# 19: show when the page was made.
# 20: sort products by price.
# 21: open the page in the browser automatically when the script finishes.
# 22: update the page design to match the derschutze website's look.

import requests
from html import escape

i = 1
all_products = list()
while True:
    response = requests.get(
        "https://derschutze.com/products.json",
        params={"limit": 250, "page": i},
    )
    response.raise_for_status()
    data = response.json()
    products = data["products"]
    if not products:
        break
    all_products += products
    i += 1

available_clothes = list()
for products in all_products:
    variants = products["variants"]
    for variant in variants:
        option1 = variant["option1"]
        available = variant["available"]
        if option1 == "large" and available == True:
            price = variant["price"]
            products["my_price"] = price
            available_clothes.append(products)
            break

tops = list()
bottom = list()
for clothes in available_clothes:
    tags = clothes["tags"]
    if "TOPS" in tags:
        tops.append(clothes)
    elif "PANTS" in tags:
        bottom.append(clothes)


print(f"Tops: {len(tops)}, pants: {len(bottom)}")

html = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>derschutze in my sizes</title>
  <style>
    body { font-family: sans-serif; max-width: 1000px; margin: 0 auto; padding: 16px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 12px; }
    .card { color: inherit; text-decoration: none; border: 1px solid #ddd; border-radius: 8px; overflow: hidden; }
    .card img, .no-image { display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: cover; background: #eee; }
    .title { font-weight: bold; padding: 6px 8px 0; }
    .details { color: #666; font-size: 14px; padding: 2px 8px 8px; }
  </style>
</head>
<body>
  <h1>derschutze in my sizes</h1>

  <h2>Tops</h2>
  <div class="grid">
    <!-- top cards go here -->
  </div>

  <h2>Pants</h2>
  <div class="grid">
    <!-- pants cards go here -->
  </div>
</body>
</html>
"""

top_cards = str()
for top in tops:
    try:
        link = f"https://derschutze.com/products/{top['handle']}"
        photo = top["images"][0]["src"]
        if "?" in photo:
            photo += "&width=500"
        else:
            photo += "?width=500"
        title = escape(top["title"])
        price = top["my_price"]
        top_cards += f"""
        <a class="card" href="{link}">
          <img src="{photo}" loading="lazy" alt="">
          <div class="title">{title}</div>
          <div class="details">{price}€.</div>
        </a>
        """
    except IndexError:
        title = escape(top["title"])
        price = top["my_price"]
        top_cards += f"""
        <a class="card" href="{link}">
          <div class="no-image"></div>
          <div class="title">{title}</div>
          <div class="details">{price}€.</div>
        </a>
        """
html = html.replace("<!-- top cards go here -->", top_cards)

pants_cards = str()
for pant in bottom:
    try:
        link = f"https://derschutze.com/products/{pant['handle']}"
        photo = pant["images"][0]["src"]
        if "?" in photo:
            photo += "&width=500"
        else:
            photo += "?width=500"
        title = escape(pant["title"])
        price = pant["my_price"]
        pants_cards += f"""
        <a class="card" href="{link}">
          <img src="{photo}" loading="lazy" alt="">
          <div class="title">{title}</div>
          <div class="details">{price}€.</div>
        </a>
        """
    except IndexError:
        title = escape(pant["title"])
        price = pant["my_price"]
        pants_cards += f"""
        <a class="card" href="{link}">
          <div class="no-image"></div>
          <div class="title">{title}</div>
          <div class="details">{price}€.</div>
        </a>
        """

html = html.replace("<!-- pants cards go here -->", pants_cards)



with open('derschutze.html', 'w', encoding="utf-8") as f:
    f.write(html)
