# Derschutze Search Tool

Der Schütze's shop page doesn't always show everything that's for sale. Some in-stock items are missing from it and from the site search, and which ones are missing changes over time. The "all" page dumps everything at once (including sold-out items), which is a pain to dig through. You also can't sort by which sizes are available. This script searches every item for sale, skips sold-out ones, lets you filter by size, and builds an HTML page with the items and their photos.
 
## Why items go missing
 
- It's not a scrolling limit. The shop page (`/collections/new`) loads 40 items at a time all the way to the end, it just doesn't list every product.
- Most products left off the shop page are old ones that really are sold out, which is fine. But for some reason a few in-stock products get left off too. Some of them only show up if you search for them, and some don't even show up in the site search.
- Missing items can come back on their own. The "titanic" hoodie only showed up after it was bought, while some other purchased items didn't come back. Probably Shopify only re-checks a product when it changes (an order changes its stock), so some products stay out of the shop page and search until then.
