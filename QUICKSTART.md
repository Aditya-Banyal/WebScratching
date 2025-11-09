# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Email
1. Copy the example config file:
   ```bash
   cp config.env.example config.env
   ```

2. Edit `config.env` with your email credentials:
   ```env
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=your_app_password
   RECIPIENT_EMAIL=recipient@example.com
   ```

### Step 3: Add Sample Data
```bash
python scripts/sample_data.py
```

This will add 8 sample products to the database, some with low stock levels.

### Step 4: Run the System

**Option A: Command Line**
```bash
python main.py
```

**Option B: Web Dashboard**
```bash
streamlit run ui/dashboard.py
```

Then open http://localhost:8501 in your browser.

### Step 5: Test the Workflow

The system will:
1. ✅ Check products in the database
2. ✅ Find products with low stock or expired items
3. ✅ Search Amazon, Flipkart, and Reliance Digital
4. ✅ Compare prices and find the best deal
5. ✅ Send email alerts (if configured)
6. ✅ Log all activities

## 📝 Adding Your Own Products

```python
from database.db_manager import DatabaseManager

db = DatabaseManager("warehouse.db")

# Add a product
db.add_product(
    name="Your Product Name",
    sku="SKU001",
    category="Electronics",
    current_stock=5,
    min_stock_level=10
)

db.close()
```

## 🔧 Troubleshooting

### Email Not Sending?
- Check your email credentials in `config.env`
- For Gmail, use an App Password (not your regular password)
- Ensure 2-Step Verification is enabled

### Scraper Not Working?
- E-commerce sites may have changed their HTML structure
- Check your internet connection
- Some sites may block automated requests

### Database Issues?
- Delete `warehouse.db` and run `sample_data.py` again
- Check file permissions

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize the AI agent in `ai_agent/price_comparator.py`
- Add more e-commerce sites in `scraper/ecommerce_scraper.py`
- Schedule automatic runs using `python main.py --schedule`

