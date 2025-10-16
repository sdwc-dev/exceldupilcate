# Duplicate Data Remover

A Streamlit application that helps you detect and remove duplicate records between yesterday's data and new data files.

## Features

- 📊 Upload CSV and Excel files for both yesterday's data and new data
- 🔍 Automatically detect duplicates based on selected columns
- 🗑️ Remove duplicate records from new data
- 📥 Download cleaned data in CSV or Excel format
- 🎯 User-friendly interface with real-time previews

## Installation

1. Make sure you have Python 3.7+ installed
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. Run the Streamlit app:

```bash
streamlit run duplicate_remover_app.py
```

2. Open your web browser and go to the URL shown in the terminal (usually `http://localhost:8501`)

3. Upload your files:
   - **Yesterday's Data**: Upload your reference data file (CSV or Excel)
   - **New Data**: Upload the new data file that may contain duplicates

4. Select the columns you want to use for duplicate detection

5. Click "Remove Duplicates" to process the data

6. Download the cleaned data in your preferred format (CSV or Excel)

## How It Works

The app compares the new data against yesterday's data using the columns you select. Any rows in the new data that match existing rows in yesterday's data (based on the selected columns) are considered duplicates and removed.

## Supported File Formats

- CSV files (.csv)
- Excel files (.xlsx)

## Requirements

- streamlit==1.28.1
- pandas==2.1.3
- openpyxl==3.1.2