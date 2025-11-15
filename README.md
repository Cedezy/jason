Cakes_and_Dessert_blog

A small Flask sample blog about cakes and desserts. This project is intentionally minimal and designed for local development.

Quick start (Windows PowerShell):

1. Create and activate a virtual environment (recommended):

   python -m venv .venv; .\.venv\Scripts\Activate.ps1

2. Install dependencies:

   pip install -r requirements.txt

3. Run the app:

   python app.py

Open http://127.0.0.1:5000 in your browser.

Project structure:

- app.py            # Flask application and routes
- templates/        # Jinja2 templates (layout, pages, posts)
- static/style.css  # Custom CSS
- static/images/    # Placeholder SVG images
- requirements.txt  # Dependencies

Notes:
- This is a sample project. For production use, configure a proper WSGI server and disable debug mode.
