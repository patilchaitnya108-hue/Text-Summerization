# Text Summarization Project

This project is a Python desktop application for automatic text summarization using:

- Logistic Regression for classification-based sentence scoring
- K-Nearest Neighbors (KNN) for similarity-based scoring
- Tkinter for the desktop GUI
- MySQL for storing generated summaries
- Scikit-learn for machine learning

## Project Structure

- [app.py](app.py) – Tkinter desktop application
- [text_summarizer.py](text_summarizer.py) – summarization logic using ML models
- [database.py](database.py) – MySQL helper functions
- [config.py](config.py) – database configuration
- [init_db.sql](init_db.sql) – MySQL schema initialization script
- [requirements.txt](requirements.txt) – required Python packages

## Database Setup

The application is configured to use:

- Host: localhost
- User: root
- Password: 20102004
- Database: text_summarizer_db

Before running the app, make sure MySQL is installed and running.

## How to Run

1. Open a terminal in this project folder.
2. Install dependencies:
   pip install -r requirements.txt
3. Start MySQL and ensure the database is available.
4. Run the app:
   python app.py

## Notes

- The app can open a .txt file and summarize it.
- Results can be stored into the MySQL database.
- If MySQL is unavailable, the app still runs in demo mode.
