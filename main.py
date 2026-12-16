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
# 16: put the card-building in one function so tops and pants share it. # DONE
# 17: support several sizes (e.g. large for tops, 32 for pants) and show the matched size. # DONE
# 18: show counts in the headings, e.g. "Tops (67)".
# 19: show when the page was made.
# 20: sort products by price.
# 21: open the page in the browser automatically when the script finishes.
# 22: update the page design to match the derschutze website's look.

import requests
from html import escape

TOP_SIZES = ["xlarge", "xxlarge"]
PANT_SIZES = ["large"]


def get_products():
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
    return all_products

def get_available(products, sizes):
    available_clothes = list()
    for product in products:
        for variant in product["variants"]:
            size = variant["option1"]
            if size in sizes and variant["available"]:
                product["my_price"] = variant["price"]
                product["my_size"] = size
                available_clothes.append(product)
                break
    return available_clothes

def split_by_type(products):
    tops = list()
    bottom = list()
    for clothes in products:
        tags = clothes["tags"]
        if "TOPS" in tags:
            tops.append(clothes)
        elif "PANTS" in tags:
            bottom.append(clothes)
    return tops, bottom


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

def build_card(product):
    link = f"https://derschutze.com/products/{product['handle']}"
    title = escape(product["title"])
    price = product["my_price"]
    size = product["my_size"]
    if product["images"]:
        photo = product["images"][0]["src"]
        if "?" in photo:
            photo += "&width=500"
        else:
            photo += "?width=500"
        picture = f'<img src="{photo}" loading="lazy" alt="">'
    else:
        picture = '<div class="no-image"></div>'

    return f"""
        <a class="card" href="{link}">
          {picture}
          <div class="title">{title}</div>
          <div class="details">Size: {size} · price: {price}€.</div>
        </a>
        """

def build_page(tops, pants):
    top_cards = str()
    for top in tops:
        top_cards += build_card(top)

    pants_cards = str()
    for pant in pants:
        pants_cards += build_card(pant)

    page = html.replace("<!-- top cards go here -->", top_cards)
    page = page.replace("<!-- pants cards go here -->", pants_cards)
    return page

if __name__ == "__main__":
    all_products = get_products()
    tops, pants = split_by_type(all_products)
    available_tops = get_available(tops, TOP_SIZES)
    available_pants = get_available(pants, PANT_SIZES)
    page = build_page(available_tops, available_pants)
    
    with open('derschutze.html', 'w', encoding="utf-8") as f:
        f.write(page)
