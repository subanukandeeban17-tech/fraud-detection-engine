#creates APIs endpoints.(user communicates with backend using APIs)
from flask import Blueprint, request, jsonify
from db_config import get_db_connection
from rule_engine import evaluate_transaction
from datetime import datetime

routes = Blueprint('routes', __name__)

@routes.route('/transaction', methods=['POST'])
def create_transaction():
    data = request.json

    try:
        user_id = data['user_id']
        amount = data['amount']
        location = data['location']
        device_id = data['device_id']
    except:
        return jsonify({"error": "Invalid input"}), 400

    risk_score, status, rules = evaluate_transaction(user_id, amount, location, device_id)

    conn = get_db_connection()
    cursor = conn.cursor()

    txn_query = """
    INSERT INTO transactions (user_id, amount, location, device_id, txn_time, status)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(txn_query, (
        user_id,
        amount,
        location,
        device_id,
        datetime.now(),
        status
    ))

    txn_id = cursor.lastrowid

    log_query = """
    INSERT INTO fraud_logs (txn_id, rule_triggered, risk_score, decision)
    VALUES (%s, %s, %s, %s)
    """
    cursor.execute(log_query, (
        txn_id,
        ", ".join(rules),
        risk_score,
        status
    ))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "transaction_id": txn_id,
        "risk_score": risk_score,
        "status": status,
        "rules_triggered": rules
    })