#!/usr/bin/env bash
# Builds the app on Render: installs packages, gets the data, creates the database.
set -e
cd "$(dirname "$0")"
pip install -r requirements.txt
python ../late-delivery-dashboard/download_data.py
python ../late-delivery-dashboard/run_sql.py
cp ../late-delivery-dashboard/data/orders_clean.csv data/
python setup_database.py
