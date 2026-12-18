# Swarna Heritage — Improved Flask Demo

## Project structure
- `backend/app.py` — Flask routes, demo authentication, cart, wishlist and order logic
- `backend/requirements.txt` — Python dependencies
- `backend/static/images/` — eight generated jewellery product photographs
- `frontend/templates/` — HTML templates with internal CSS and small JavaScript interactions

## Run on Windows (VS Code terminal)
1. Extract this ZIP.
2. Open the extracted `South_Indian_Wedding_Jewellery_Improved` folder in VS Code.
3. Open Terminal → New Terminal.
4. Run `cd backend`
5. Run `python -m pip install -r requirements.txt`
6. Run `python app.py`
7. Open `http://127.0.0.1:5000` in Chrome.

Python 3.10+ is recommended. Keep the terminal open while testing. Press Ctrl+C to stop Flask.

## Demo notes
- Product photographs are AI-generated catalogue visuals, not photographs of actual items for sale.
- Names, descriptions and prices are sample project data.
- Checkout creates a local demo order only. No payment gateway or real payment is connected.
- SQLite database `jewellery.db` is created automatically in the backend folder.
- This starter uses SQLite locally. AWS EC2/DynamoDB/SNS integration is not included yet.
- Before public deployment, set a strong secret key, turn debug off, validate all inputs and configure production hosting.
