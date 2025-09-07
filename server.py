
from flask import Flask, request, jsonify, redirect, send_file
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json
import uuid
from datetime import datetime

app = Flask(__name__)

# Google Sheets Setup
scope = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
client = gspread.authorize(creds)
sheet = client.open_by_key('your_google_sheet_id_here').sheet1

data_store = {}

@app.route('/add_record', methods=['POST'])
def add_record():
    data = request.json
    record_id = str(uuid.uuid4())
    data['id'] = record_id
    data['timestamp'] = datetime.now().isoformat()
    data_store[record_id] = data
    # Save to Google Sheets
    row = [data.get('id'), data.get('client_name'), data.get('vendor_name'), data.get('status'), data.get('timestamp')]
    sheet.append_row(row)
    return jsonify({"message": "Record added", "id": record_id})

@app.route('/download_excel', methods=['GET'])
def download_excel():
    return send_file('report.xlsx', as_attachment=True)

@app.route('/redirect/<status>', methods=['GET'])
def handle_redirect(status):
    rid = request.args.get('rid')
    if not rid or rid not in data_store:
        return "Invalid request", 400
    data_store[rid]['status'] = status
    data_store[rid]['timestamp'] = datetime.now().isoformat()
    # Save to Google Sheets
    row = [data_store[rid].get('id'), data_store[rid].get('client_name'), data_store[rid].get('vendor_name'), status, data_store[rid]['timestamp']]
    sheet.append_row(row)
    return f"Status updated: {status}"

@app.route('/admin', methods=['GET'])
def admin_ui():
    return send_file('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
