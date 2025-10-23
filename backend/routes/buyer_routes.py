from flask import Flask,jsonify,request,Blueprint
from bson import ObjectId
from database import mongo
from datetime import datetime
from services.jwtRequired import token_required

buyer_bp=Blueprint('buyer',__name__)
@buyer_bp.route('/listings',methods=["GET"])
def get_all_listings():
    try:
        crop_name = request.args.get("crop")
        location = request.args.get("location")

        query = {}
        if crop_name:
            query["crop_name"] = {"$regex": crop_name, "$options": "i"}  # Case-insensitive
        if location:
            query["location"] = {"$regex": location, "$options": "i"}

        listing = list(mongo.db.listing.find({}))

        for item in listing:
            item["_id"] = str(item["_id"])
            item["farmerId"] = str(item["farmerId"]) if "farmerId" in item else None

        return jsonify({"success": True, "count": len(listing), "data": listing}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@buyer_bp.route("/order",methods=["POST"])
@token_required(role='buyer')
def place_order(current_user):
    try:
        data = request.get_json()
        listing_id = data.get("listing_id")
        quantity = data.get("quantity", 1)

        if not listing_id:
            return jsonify({"success": False, "message": "Listing ID is required"}), 400
        listing = mongo.db.listing.find_one({"_id": ObjectId(listing_id)})
        if not listing:
            return jsonify({"success": False, "message": "Listing not found"}), 404
        order = {
            "buyerId": str(current_user["_id"]),
            "buyerName": current_user["name"],
            "listingId": str(listing["_id"]),
            "listingTitle": listing["crop_name"],
            "farmerId": listing["farmer_id"],
            "quantity": quantity,
            "pricePerUnit": listing["price"],
            "totalPrice": listing["price"] * quantity,
            "status": "pending",
            "createdAt": datetime.utcnow()
        }

        mongo.db.orders.insert_one(order)

        return jsonify({"success": True, "message": "Order placed successfully!", "order": order}), 201

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@buyer_bp.route("/orders", methods=["GET"])
@token_required(role="buyer")
def get_my_orders(current_user):
    try:
        buyer_id = str(current_user["_id"])
        orders = list(mongo.db.orders.find({"buyerId": buyer_id}))

        for order in orders:
            order["_id"] = str(order["_id"])

        return jsonify({
            "success": True,
            "count": len(orders),
            "data": orders
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@buyer_bp.route("/cancel_order/<order_id>")
@token_required(role="buyer")
def cancel_order(current_user,order_id):
    result=mongo.db.orders.delete_one({
        "_id":ObjectId(order_id),
        "buyerId":str(current_user["_id"]),
        "status":"pending"
    })
    if result.deleted_count==0:
        return jsonify({"success": False, "message": "Cannot cancel this order"}),400
    return jsonify({"success": True, "message": "Order cancelled"}), 200