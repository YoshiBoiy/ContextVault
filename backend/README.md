# ContextVault Backend

## Setup
1. Create a virtual environment: `python -m venv venv`
2. Activate it: `source venv/bin/activate`
3. Install dependencies: `pip install fastapi uvicorn motor pymongo`
4. Run the server: `uvicorn main:app --reload`

## Environment Variables
- `MONGODB_URL`: Your MongoDB Atlas connection string.
