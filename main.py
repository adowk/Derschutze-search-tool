import requests
# project todo list:
# 0: look at products.json in the browser to learn its shape. # DONE
# 1: download one page and print the first title and the product count. # DONE
# 2: download every page (loop until a page comes back empty). # DONE
# 3: for one product, print each variant's size and whether it's in stock.
# 4: keep only products that have one of my sizes in stock.
# 5: sort products into tops and bottoms using words in the title.
# 6: print the results to the terminal.
# 7: save the results as an HTML page with pictures and links.
# 8: show the price of the size that's in stock, not just the first variant.
# 9: make the image link work even if it has no "?" in it.

i = 1
all_products = list()
while True:
# download page i
    response = requests.get(
        "https://derschutze.com/products.json",
        params={"limit": 250, "page": i},
    )
# check for errors
    response.raise_for_status()
# turn it into Python data and get the products list. Idk forwards
    data = response.json()
    products = data["products"]
    if not products:
        break
    all_products += products
    i += 1
)
