from database.save_to_mongodb import ProductSaver

saver = ProductSaver()

def parse(products, site):
    for product in products:
        try:
            name_price, stock_status = product.strip("|").rsplit('|', 2)
            product_name, product_price = name_price.strip().rsplit('=', 1)

            product_name = product_name.strip()
            cleaned_price = product_price.replace(" TL", "").replace(".", "").replace(",", ".")
            product_price = float(cleaned_price.strip())
            stock_status = stock_status.replace("|", "").strip()
            product_stock = False if stock_status.lower() == "out of stock" else True

            saver.save(site, product_name, product_price, product_stock)

        except Exception as e:
            print(f"Hata oluştu: {product} -> {e}")