#!/bin/bash
echo "Running BTC Price Tracker..."
python -m src.main "$@"
echo ""
echo "Done! Check output/ folder for results."