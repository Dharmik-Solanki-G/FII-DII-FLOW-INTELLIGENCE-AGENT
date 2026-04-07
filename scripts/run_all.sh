#!/bin/bash
# run_all.sh — Start both FastAPI and Streamlit

echo "Starting FLOWSENSE-IN..."

# Start FastAPI in background
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
FASTAPI_PID=$!
echo "FastAPI started (PID: $FASTAPI_PID)"

# Wait for FastAPI to be ready
sleep 3

# Start Streamlit
cd ../frontend
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 &
STREAMLIT_PID=$!
echo "Streamlit started (PID: $STREAMLIT_PID)"

echo ""
echo "FLOWSENSE-IN running:"
echo "  API:       http://localhost:8000"
echo "  Dashboard: http://localhost:8501"
echo "  API Docs:  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

wait
