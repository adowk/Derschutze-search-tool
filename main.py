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
# 22: update the page design to match the derschutze website's look. # DONE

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
    :root {
      --bg: #000000;
      --text: #ffffff;
      --muted: #8c8c8c;
      --red: #e3001b;
      --photo-bg: #ffffff;
      --font: "Courier New", Courier, monospace;
    }
    * { box-sizing: border-box; }
    body { margin: 0; background: var(--bg); color: var(--text); font-family: var(--font);
           font-weight: bold; font-size: 16px; }
    a { color: inherit; text-decoration: none; }

    /* the page fills the window; only the product area scrolls */
    .page { display: flex; gap: 16px; height: 100vh; min-height: 560px; max-width: 1069px;
            margin: 0 auto; padding: 78px 16px 0; }
    aside { flex: 0 0 192px; min-width: 0; }
    main { flex: 0 1 705px; min-width: 0; display: flex; flex-direction: column; }
    .products { flex: 1; min-height: 0; overflow-y: auto; }

    /* red scrolling bar */
    .marquee { overflow: hidden; white-space: nowrap; background: var(--red);
               font-size: 13px; line-height: 16px; }
    .marquee span { display: inline-block; animation: scroll 12s linear infinite; }
    @keyframes scroll { from { transform: translateX(0); } to { transform: translateX(-50%); } }

    /* white-bordered boxes */
    .box { border: 2px solid var(--text); padding: 8px; margin-top: 10px; }
    .box + .box { margin-top: 18px; }
    h1 { margin: 0; font-size: 24px; line-height: 1.15; }
    .box-head { border-bottom: 2px solid var(--text); padding-bottom: 6px; margin-bottom: 8px;
                font-size: 18px; text-transform: uppercase; }
    .box p { margin: 0 0 6px; }
    .label { color: var(--muted); }
    .buttons { display: flex; gap: 12px; margin-top: 10px; }
    .buttons a { flex: 1; border: 1px solid var(--text); padding: 2px 0; text-align: center; }
    .buttons a:hover { background: var(--text); color: var(--bg); }

    /* category row and grey section labels */
    .tabs { flex: none; display: flex; gap: 10px; line-height: 22px; text-transform: uppercase; }
    .tabs a:hover, .links a:hover { text-decoration: underline; }
    h2 { margin: 0; font-size: 14px; line-height: 22px; color: var(--muted); }
    .grid + h2 { margin-top: 26px; }

    /* photo grid */
    .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; }
    .card { position: relative; display: block; }

    /* each tile is a sideways strip of all the product's photos, sideways only */
    .photo { display: flex; aspect-ratio: 1 / 1; overflow-x: auto; overflow-y: hidden;
             scroll-snap-type: x mandatory; overscroll-behavior-x: contain;
             background: var(--photo-bg); }
    .photo img { flex: 0 0 100%; width: 100%; aspect-ratio: 1 / 1; object-fit: cover;
                 scroll-snap-align: start; }
    /* the thin black line at the bottom of each tile, and no up/down bar */
    .photo::-webkit-scrollbar { height: 2px; width: 0; }
    .photo::-webkit-scrollbar-track { background: transparent; }
    .photo::-webkit-scrollbar-thumb { background: #000000; }

    /* name + price on hover; pointer-events: none lets you still swipe the photos */
    .info { position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center;
            align-items: center; padding: 10px; text-align: center; line-height: 1.5;
            background: rgba(255, 255, 255, 0.85); color: #000000; opacity: 0;
            transition: opacity 0.2s; pointer-events: none; }
    .card:hover .info { opacity: 1; }
    .info .size { color: #666666; font-size: 14px; }

    /* footer under the grid */
    footer { flex: none; padding: 15px 0 7px; }
    .links { display: flex; justify-content: flex-end; gap: 16px; font-size: 14px; line-height: 22px; }
    .note { margin: 84px 0 0; font-size: 12px; line-height: 14px; font-weight: normal; color: var(--muted); }

    /* phones: column goes on top, the whole page scrolls, 2 photos per row */
    @media (max-width: 760px) {
      .page { flex-direction: column; height: auto; min-height: 0; padding-top: 16px; }
      aside, main { flex: none; }
      .products { overflow: visible; }
      .grid { grid-template-columns: repeat(2, 1fr); }
      .note { margin-top: 32px; }
    }
    /* no hover on touch screens: show the text under the photo instead */
    @media (hover: none) {
      .info { position: static; opacity: 1; background: none; color: var(--text);
              padding: 6px 2px 12px; font-size: 14px; }
      .info .size { color: var(--muted); }
    }
    @media (prefers-reduced-motion: reduce) {
      .marquee span { animation: none; }
    }
  </style>
</head>
<body>
  <div class="page">
    <aside>
      <div class="marquee"><span>only in stock · only my sizes · only in stock · only my sizes · </span></div>
      <div class="box"><h1>derschutze in my sizes</h1></div>
      <div class="box">
        <div class="box-head">My sizes</div>
        <p><span class="label">tops</span><br><!-- top sizes go here --></p>
        <p><span class="label">pants</span><br><!-- pant sizes go here --></p>
        <div class="buttons">
          <a href="https://derschutze.com/collections/new">shop</a>
          <a href="https://derschutze.com/cart">cart</a>
        </div>
      </div>
    </aside>

    <main>
      <nav class="tabs">
        <a href="#tops">Tops</a>
        <a href="#pants">Pants</a>
      </nav>

      <div class="products">
        <h2 id="tops">tops:</h2>
        <div class="grid">
          <!-- top cards go here -->
        </div>

        <h2 id="pants">pants:</h2>
        <div class="grid">
          <!-- pants cards go here -->
        </div>
      </div>

      <footer>
        <nav class="links">
          <a href="#tops">tops</a>
          <a href="#pants">pants</a>
          <a href="https://derschutze.com/collections/new">shop</a>
          <a href="https://derschutze.com/cart">cart</a>
        </nav>
        <p class="note">only in-stock items in my sizes · data from derschutze.com</p>
      </footer>
    </main>
  </div>
</body>
</html>
"""

def image_url(image):
    src = image["src"]
    if "?" in src:
        return src + "&width=500"
    return src + "?width=500"

def build_card(product):
    link = f"https://derschutze.com/products/{product['handle']}"
    title = escape(product["title"])
    price = "€" + product["my_price"].replace(".", ",")
    size = product["my_size"]

    # all photos go in the sideways strip
    # no photos -> the white .photo box is the placeholder
    pictures = ""
    for image in product["images"]:
        pictures += f'<img src="{image_url(image)}" loading="lazy" alt="">'

    return f"""
        <a class="card" href="{link}">
          <div class="photo">{pictures}</div>
          <div class="info">
            <div>{title}</div>
            <div>{price}</div>
            <div class="size">size: {size}</div>
          </div>
        </a>
        """

def build_page(tops, pants):
    top_cards = str()
    for top in tops:
        top_cards += build_card(top)

    pants_cards = str()
    for pant in pants:
        pants_cards += build_card(pant)

    page = html.replace("<!-- top sizes go here -->", escape(", ".join(TOP_SIZES)))
    page = page.replace("<!-- pant sizes go here -->", escape(", ".join(PANT_SIZES)))
    page = page.replace("<!-- top cards go here -->", top_cards)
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
