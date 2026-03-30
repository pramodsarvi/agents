#!/bin/bash

# Navigate to project root
cd "$(dirname "$0")/.." || exit

# Check for venv
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "Streamlit not found. Installing..."
    pip install streamlit httpx
fi

echo "Starting Streamlit UI..."
echo "Ensure the API server is running in a separate terminal!"
echo ""

streamlit run src/ui/streamlit_app.py --server.port 8501
