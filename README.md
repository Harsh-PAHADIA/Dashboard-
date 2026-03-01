# Manufacturing ERP Data Visualization Dashboard

This Manufacturing ERP Data Visualization Dashboard is a high-performance satellite program designed to drive digital transformation (DX) by automating the extraction, processing, and visualization of internal core system data. Built with Python, Streamlit, and SQLite, the platform bridges the gap between raw data and operational needs, achieving a 92 percent increase in efficiency compared to manual spreadsheet-based reporting. The system features a bilingual English and Japanese interface, automated multi-departmental Excel report generation, and real-time KPI tracking for sales, production utilization, and order completion. By eliminating repetitive manual clerical work and providing structured, decision-ready outputs, this project demonstrates a practical application of business process automation within a modern manufacturing environment.

## Features

- Bilingual Support: Full interface translations for English and Japanese.
- Dark Theme: High-contrast, professional dark mode UI for optimal readability.
- Automated Reporting: Generate consolidated multi-sheet Excel reports with a single click.
- Real-time Analytics: Dynamic dashboards for Sales, Production Load, Order Completion, and Error Logs.
- Data Integration: Automated extraction and processing of core system data to reduce manual input.
- Performance: Streamlit caching implemented for near-instant data loading and filtering.

## Tech Stack

- Backend: Python 3.12, SQLite
- Frontend: Streamlit
- Data Processing: Pandas, NumPy
- Visualization: Plotly
- Formatting: Openpyxl (Excel export)

## Setup and Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Initialize the database:
   ```bash
   python setup_db.py
   ```

3. Run the application:
   ```bash
   streamlit run app.py
   ```

## Project Structure

- src/database: Database connection and query management.
- src/modules: Individual dashboard pages and rendering logic.
- src/utils: Centralized data processing and internationalization (i18n) logic.
- data: Directory for the SQLite database file.
