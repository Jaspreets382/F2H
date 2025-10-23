from flask import Blueprint, jsonify, request
from pymongo import MongoClient
from bson import ObjectId
from services.service import verify_jwt
from config import MONGO_URI
from database import mongo
from services.jwtRequired import token_required
farmer_bp=Blueprint('farmer',__name__)

# client= MongoClient(MONGO_URI)
# db=client['FarmToHome']
db=mongo.db
farmer_collection=db["listing"]
farmer_order=db["orders"]


@farmer_bp.route("/create",methods=["POST"])
@token_required(role='farmer')
def create_listing(current_user):
    # token = request.headers.get("Authorization")
    # if not token:
    #     return jsonify({"error": "Missing token"}), 401
    
    # user = verify_jwt(token)
    # if not user:
    #     return jsonify({"error": "Invalid or expired token"}), 401
    
    data=request.get_json()
    required_fields=['crop_name','price','quantity','harvest_date']
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400
    
    listing = {
        "farmer_id": str(current_user["user_id"]),
        "crop_name": data["crop_name"],
        "price": data["price"],
        "quantity": data["quantity"],
        "harvest_date": data["harvest_date"],
        "location": data.get("location", ""),
        "photo_url": data.get("photo_url", ""),
    }
    result=farmer_collection.insert_one(listing)
    return jsonify({"message":"Listing created successfully ","id":str(result.inserted_id),'':result}),201

@farmer_bp.route("/mylistings",methods=["GET"])
def get_my_lsitings():
    token=request.headers.get("Authorization")
    if not token:
        return jsonify({"error": "Missing token"}), 401

    user = verify_jwt(token)
    if not user:
        return jsonify({"error": "Invalid or expired token"}), 401
    
    listings=list(farmer_collection.find({"farmer_id":user["user_id"]}))
    for listing in listings:
        listing["_id"]=str(listing["_id"])
    return jsonify(listings),200

@farmer_bp.route("/orders",methods=["GET"])
@token_required(role="farmer")
def get_orders(current_user):
    # token=request.headers.get("Authorization")
    # if not token:
    #     return jsonify({"error": "Missing token"}), 401

    # user = verify_jwt(token)
    # if not user:
    #     return jsonify({"error": "Invalid or expired token"}), 401
    
    listings=list(farmer_order.find({"farmerId":str(current_user["_id"])}))
    for listing in listings:
        listing["_id"]=str(listing["_id"])
    return jsonify(listings),200,

@farmer_bp.route("/orders/<order_id>",methods=["PATCH"])
@token_required(role='farmer')
def update_order_status(current_user,order_id):
    try:
        data = request.get_json()
        new_status = data.get("status")

        if not new_status:
            return jsonify({"error": "Status is required"}), 400
        
        mongo.db.orders.update_one(
            {
                "_id":ObjectId(order_id),"farmerId":str(current_user["_id"])
            },
            {
                "$set":{"status":new_status}
            }
        )
        return jsonify({"success":True,"message":"Order status has been updated"}),200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500