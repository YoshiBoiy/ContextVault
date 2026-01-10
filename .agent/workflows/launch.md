---
description: how to launch the full NeuroVault system
---
1. Open a terminal and start the **Backend Relay**:
// turbo
```bash
cd backend && source venv/bin/activate && uvicorn main:app --host 0.0.0.0 --port 8000
```
2. Open a second terminal and start the **3D Dashboard**:
// turbo
```bash
cd frontend && npm run dev
```
3. Open your browser to `http://localhost:3000`.
4. Run the **Demo Seeder** (first time only):
// turbo
```bash
python seed_demo.py
```
