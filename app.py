from flask import Flask, render_template, request, jsonify, send_file
import mysql.connector
from mysql.connector import Error
import pandas as pd
import random
import os
from datetime import datetime
import smtplib  # For email notifications (placeholder)
# SMS integration can be added later with Twilio or other services

app = Flask(__name__)

# ------------------- MySQL Database Connection -------------------
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='aero3d',
            user='root',        # replace with your MySQL username
            password='root' # replace with your MySQL password
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# ------------------- Routes for Frontend Pages -------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/dashboard_home')
def dashboard_home():
    return render_template('dashboard_home.html')

@app.route('/inventory')
def inventory():
    return render_template('inventory.html')

@app.route('/supplier_network')
def supplier_network():
    return render_template('supplier_network.html')

@app.route('/quality_prediction')
def quality_prediction():
    return render_template('quality_prediction.html')

@app.route('/logistics')
def logistics():
    return render_template('logistics.html')

@app.route('/alerts')
def alerts():
    return render_template('alerts.html')

@app.route('/data_management')
def data_management():
    return render_template('data_management.html')

@app.route('/settings')
def settings():
    return render_template('settings.html')

@app.route('/demand_forecast')
def demand_forecast():
    return render_template('demand_forecast.html')

@app.route('/production_schedule')
def production_schedule():
    return render_template('production_schedule.html')

# ------------------- API Endpoints for Data Fetching -------------------

# Inventory Data
@app.route('/api/inventory')
def api_inventory():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM inventory")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Supplier Data
@app.route('/api/suppliers')
def api_suppliers():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM suppliers")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Quality Prediction Data
@app.route('/api/quality')
def api_quality():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM quality_prediction")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Logistics Data
@app.route('/api/logistics')
def api_logistics():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM logistics")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Alerts Data
@app.route('/api/alerts')
def api_alerts():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM alerts ORDER BY created_at DESC")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Demand Forecast Data
@app.route('/api/demand_forecast')
def api_demand_forecast():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM demand_forecast")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Production Schedule Data
@app.route('/api/production_schedule')
def api_production_schedule():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM production_schedule")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(result)

# Update Production Units (POST)
@app.route('/api/update_production_units', methods=['POST'])
def api_update_production_units():
    data = request.get_json()
    if not data or 'adjustments' not in data:
        return jsonify({'status': 'error', 'message': 'Invalid request'}), 400

    adjustments = data['adjustments']
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for item in adjustments:
            schedule_id = item['schedule_id']
            units = item['units']
            cursor.execute("""
                UPDATE production_schedule
                SET units = %s
                WHERE schedule_id = %s
            """, (units, schedule_id))
        conn.commit()
        return jsonify({'status': 'success', 'message': 'Production units updated successfully'})
    except Error as e:
        print(f"Error updating production units: {e}")
        return jsonify({'status': 'error', 'message': 'Failed to update units'}), 500
    finally:
        cursor.close()
        conn.close()

# Historical Data Upload (CSV/XLSX)
@app.route('/api/upload_data', methods=['POST'])
def api_upload_data():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file uploaded'})
    
    file = request.files['file']
    filename = file.filename
    if filename.endswith('.csv'):
        df = pd.read_csv(file)
    elif filename.endswith(('.xls', '.xlsx')):
        df = pd.read_excel(file)
    else:
        return jsonify({'status': 'error', 'message': 'Invalid file type'})
    
    # Placeholder: save to MySQL historical_data table
    conn = get_db_connection()
    cursor = conn.cursor()
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO historical_data (part_name, date, produced_units, defects, stock_level, demand, supplier_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (
            row.get('part_name'),
            row.get('date'),
            row.get('produced_units',0),
            row.get('defects',0),
            row.get('stock_level',0),
            row.get('demand',0),
            row.get('supplier_id')
        ))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'status': 'success', 'message': 'Data uploaded successfully'})

# CSV Export Example
@app.route('/api/export_inventory')
def export_inventory():
    conn = get_db_connection()
    df = pd.read_sql("SELECT * FROM inventory", conn)
    filepath = "inventory_export.csv"
    df.to_csv(filepath, index=False)
    conn.close()
    return send_file(filepath, as_attachment=True)

# ------------------- Placeholder for ML Integration -------------------
def predict_demand(part_name):
    # TODO: integrate real ML model
    return random.randint(50, 150)


# ------------------- Demand Prediction API -------------------

@app.route('/api/predict_demand')
def api_predict_demand():
    conn = get_db_connection()
    if conn is None:
        return jsonify([])

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT DISTINCT part_name FROM inventory")
    parts = cursor.fetchall()

    predictions = []

    for p in parts:
        demand = predict_demand(p['part_name'])
        predictions.append({
            "part_name": p['part_name'],
            "predicted_demand": demand
        })

    cursor.close()
    conn.close()

    return jsonify(predictions)


def predict_defect(part_name, batch_id):
    # TODO: integrate real ML model
    prob = random.uniform(0, 1)
    if prob < 0.2:
        risk = 'Low'
    elif prob < 0.5:
        risk = 'Medium'
    else:
        risk = 'High'
    return prob, risk

# ------------------- Placeholder for Alerts via Email/SMS -------------------
def send_email_alert(to_email, subject, message):
    # TODO: integrate SMTP or other email service
    print(f"Email Alert sent to {to_email}: {subject} - {message}")

def send_sms_alert(to_number, message):
    # TODO: integrate Twilio or other SMS service
    print(f"SMS Alert sent to {to_number}: {message}")

# ------------------- Inventory Alerts Endpoint -------------------
@app.route('/api/alerts_inventory', methods=['POST'])
def api_alerts_inventory():
    data = request.get_json()
    if not data or 'alerts' not in data:
        return jsonify({'status': 'error', 'message': 'Invalid request'}), 400

    alerts = data['alerts']
    # For demonstration, we just print and optionally send email/SMS
    for alert_msg in alerts:
        print(f"[ALERT] {alert_msg}")
        # Example: send email to admin
        send_email_alert('admin@example.com', 'Inventory Alert', alert_msg)
        # Example: send SMS to manager
        send_sms_alert('+911234567890', alert_msg)

    return jsonify({'status': 'success', 'message': f'{len(alerts)} alerts processed'})


# ------------------- Run Flask -------------------
if __name__ == '__main__':
    app.run(debug=True)
