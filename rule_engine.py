#applies fraud rules(amount>50000,new device,location change,odd hours,frequency transactions)
from datetime import datetime, timedelta
from db_config import get_db_connection

#if transaction amount is>50000, adds 30 risk points
def check_high_amount(amount):
    if amount > 50000:
        return 30, "High Amount"
    return 0, None
#checks db for transaction in the last 1 minute, if more than 3-adds 25 points
def check_frequent_transactions(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()#opens db connections,cursur is used to run the sql queries

    one_minute_ago = datetime.now() - timedelta(minutes=1)#gets current time and subtract 1 min

    query = """
    SELECT COUNT(*) FROM transactions
    WHERE user_id=%s AND txn_time >= %s
    """
    cursor.execute(query, (user_id, one_minute_ago))#send the query to database and replaces s with actual value
    count = cursor.fetchone()[0]#returns the result

    cursor.close()
    conn.close()

    if count >= 3:
        return 25, "Frequent Transactions"
    return 0, None
#gets last transaction location, and current if they are diff then adds 20 points
def check_location_change(user_id, location):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    SELECT location FROM transactions
    WHERE user_id=%s
    ORDER BY txn_time DESC LIMIT 1 
    """
    cursor.execute(query, (user_id,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result and result[0] != location:#if results exists,last transaction location!=current location 
        return 20, "Location Change"
    return 0, None
#checks if the device is used before if first time,adds 15 points
def check_new_device(user_id, device_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    SELECT COUNT(*) FROM transactions
    WHERE user_id=%s AND device_id=%s
    """
    cursor.execute(query, (user_id, device_id))
    count = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    if count == 0:
        return 15, "New Device"
    return 0, None
#if transaction is between 12AM to 4Am then,adds 20 points
def check_odd_hours():
    hour = datetime.now().hour#extracts only the hour from current time
    if 0 <= hour <= 4:# checks if the time is odd.0=12am, 1=1am, 2=2am..4=4am
        return 20, "Odd Hours"
    return 0, None
#runs all rules, adds all risk scores,collects triggered rule names, gives final decision.
#<40=safe, 40-70=suspecious, >70=fraud
def evaluate_transaction(user_id, amount, location, device_id):
    total_risk = 0
    triggered_rules = []#stores reasons

    rules = [
        check_high_amount(amount),
        check_frequent_transactions(user_id),
        check_location_change(user_id, location),
        check_new_device(user_id, device_id),
        check_odd_hours()
    ]
#Each function returns score and reason and are stored in rules
    for score, rule in rules:  
        total_risk += score
        if rule:
            triggered_rules.append(rule)

    if total_risk < 40:
        decision = "SAFE"
    elif total_risk <= 70:
        decision = "SUSPICIOUS"
    else:
        decision = "FRAUD"

    return total_risk, decision, triggered_rules