import json
import re
from urllib.parse import urljoin

def read_json_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def clean_price(value):
    if not value:
        return 0.0

    value = re.sub(r"[^\d.]", "", str(value))

    try:
        return float(value)
    except:
        return 0.0

# Helper function to normalize keys to lowercase and snake_case
def normalize_key(text):
    return (
        str(text)
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
    )


data = read_json_file(r"C:\Users\aryan.patil\Desktop\Web Scraping\AJIO-2.json")

product_details = data.get("product", {}).get("productDetails", {})
result = {}

# Basic Details
result["brand_name"] = product_details.get("brandName", "")
result["product_name"] = product_details.get("name", "")
result["product_code"] = product_details.get("code", "")

# Ratings
aggregate_rating = product_details.get("ratingsResponse", {}).get("aggregateRating", {})
result["average_rating"] = float(aggregate_rating.get("averageRating", 0))
result["num_user_ratings"] = int(aggregate_rating.get("numUserRatings", 0))

# Base Options Data
base_options = product_details.get("baseOptions", [])
option_data = {}

if base_options:
    options = base_options[0].get("options", [])
    if isinstance(options, list) and options:
        option_data = options[0]

price_data = option_data.get("priceData", {})
was_price_data = option_data.get("wasPriceData", {})
model_image = option_data.get("modelImage", {})

result["price"] = price_data.get("value") or clean_price(price_data.get("formattedValue", ""))
result["mrp"] = was_price_data.get("value") or clean_price(was_price_data.get("formattedValue", ""))
result["discount"] = price_data.get("discountPercent", "")

base_url = "https://www.ajio.com"
raw_url = option_data.get("url", "")
result["url"] = urljoin(base_url, raw_url)
result["color"] = option_data.get("color", "")

# Images
result["main_image"] = model_image.get("url", "")

other_images = []
for image in product_details.get("images", []):
    if not isinstance(image, dict):
        continue
    image_url = image.get("url")
    if image_url and image_url not in other_images:
        other_images.append(image_url)
result["other_images"] = other_images


# ==========================================
# PRODUCT DETAILS (NORMALIZED KEYS)
# ==========================================
product_details_dict = {}

# Normalized featureData keys
for feature in product_details.get("featureData", []):
    name = feature.get("name", "").strip()
    values = feature.get("featureValues", [])
    
    if values and name:
        clean_key = normalize_key(name)
        product_details_dict[clean_key] = values[0].get("value", "")

# Normalized mandatoryInfo keys
for item in product_details.get("mandatoryInfo", []):
    key = item.get("key", "").strip()
    value = item.get("title", "").strip()
    
    if key:
        clean_key = normalize_key(key)
        product_details_dict[clean_key] = value

# Normalized specific hardcoded keys
product_details_dict[normalize_key("Product Code")] = (option_data.get("code") or product_details.get("code", ""))

mrp_text = was_price_data.get("formattedValue", "")
if mrp_text:
    product_details_dict[normalize_key("MRP")] = (
        f"{mrp_text} inclusive of all taxes"
        "(MRP changes as per size selection)"
    )

# Assign to main schema
result["product_details"] = product_details_dict


# ==========================================
# VARIANTS
# ==========================================
variants = []
variant_options = product_details.get("variantOptions", [])

for variant in variant_options:
    if not isinstance(variant, dict):
        continue

    v_price_data = variant.get("priceData", {})
    v_was_price_data = variant.get("wasPriceData", {})

    variants.append({
        "size": variant.get("scDisplaySize", ""),
        "product_code": variant.get("code", ""),
        "price": (
            v_was_price_data.get("value")
            or clean_price(v_was_price_data.get("formattedValue", ""))
        ),
        "discount": v_price_data.get("discountPercent", ""),
        "selling_price": (
            v_price_data.get("value")
            or clean_price(v_price_data.get("formattedValue", ""))
        )
    })

result["variants"] = variants

# Final output configuration - Saving to ajioout.json
output_file = "ajioout.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=4, ensure_ascii=False)

print(f"Output successfully saved to {output_file}")