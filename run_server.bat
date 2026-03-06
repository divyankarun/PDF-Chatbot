@echo off
echo Starting PDF ChatBot Server...
set KMP_DUPLICATE_LIB_OK=TRUE
python backend/app.py
pause
