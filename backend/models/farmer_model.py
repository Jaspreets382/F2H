def listing_schema(data):
    return {
        "id": str(data["_id"]),
        "crop_name": data["crop_name"],
        "price": data["price"],
        "quantity": data["quantity"],
        "harvest_date": data["harvest_date"],
        "photo_url": data.get("photo_url", ""),
        "location": data.get("location", "")
    }
