# Smart Warehouse Reorder Assistant

An intelligent Python system that automatically monitors warehouse inventory, searches multiple e-commerce websites for products, compares prices, and sends email alerts when items are expired or running low.

## 🎯 Features

- **Automated Inventory Monitoring**: Tracks product stock levels and expiry dates
- **Multi-Vendor Price Comparison**: Searches Amazon, Flipkart, and Reliance Digital
- **AI-Powered Recommendations**: Intelligently compares prices and selects best deals
- **Email Alerts**: Sends automated reorder notifications with product details and purchase links
- **SQLite Database**: Stores product information, stock levels, and reorder history
- **Web Dashboard**: Streamlit-based UI for monitoring and management
- **Scheduled Execution**: Can run automatically at specified intervals

## 📁 Project Structure

```
smart_warehouse_reorder_assistant/
├── database/
│   └── db_manager.py          # Database operations
├── scraper/
│   └── ecommerce_scraper.py   # Web scraping for e-commerce sites
├── ai_agent/
│   └── price_comparator.py    # Price comparison and recommendation
├── email/
│   └── email_sender.py        # Email automation
├── workflow/
│   └── main_workflow.py       # Main orchestration logic
├── config/
│   └── config.py              # Configuration management
├── ui/
│   └── dashboard.py           # Streamlit dashboard
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── config.env.example         # Example configuration file
└── README.md                  # This file
```

## 🚀 Installation

1. **Clone or download this project**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure settings**:
   - Copy `config.env.example` to `config.env`
   - Edit `config.env` with your email credentials:
     ```env
     SENDER_EMAIL=your_email@gmail.com
     SENDER_PASSWORD=your_app_password  # Use app password for Gmail
     RECIPIENT_EMAIL=recipient@example.com
     ```

## 📧 Email Setup (Gmail)

For Gmail, you need to use an **App Password**:

1. Go to your Google Account settings
2. Enable 2-Step Verification
3. Generate an App Password
4. Use that password in `config.env`

## 💻 Usage

### Command Line

**Run once**:
```bash
python main.py
```

**Run on schedule** (every hour by default):
```bash
python main.py --schedule
```

**Process a specific product**:
```bash
python main.py --product-id 1
```

**Use custom config file**:
```bash
python main.py --config my_config.env
```

### Web Dashboard

Launch the Streamlit dashboard:
```bash
streamlit run ui/dashboard.py
```

Then open your browser to `http://localhost:8501`

### Python API

```python
from workflow.main_workflow import WarehouseReorderWorkflow

# Initialize workflow
workflow = WarehouseReorderWorkflow(
    db_path="warehouse.db",
    sender_email="your_email@gmail.com",
    sender_password="your_password",
    recipient_email="recipient@example.com"
)

# Run workflow
results = workflow.run_workflow()

# Process single product
result = workflow.run_single_product(product_id=1)

# Close connection
workflow.close()
```

## 🗄️ Database Schema

### Products Table
- `id`: Primary key
- `name`: Product name
- `sku`: Stock keeping unit (unique)
- `category`: Product category
- `current_stock`: Current inventory level
- `min_stock_level`: Minimum stock threshold
- `expiry_date`: Expiry date (optional)
- `created_at`, `updated_at`: Timestamps

### Reorder Logs Table
- `id`: Primary key
- `product_id`: Foreign key to products
- `product_name`: Product name
- `trigger_reason`: "Low Stock" or "Expired"
- `best_price`: Best price found
- `best_vendor`: Vendor name
- `vendor_link`: Purchase link
- `email_sent`: Boolean flag
- `email_sent_at`: Timestamp
- `created_at`: Timestamp

### Price History Table
- `id`: Primary key
- `product_id`: Foreign key to products
- `vendor`: Vendor name
- `price`: Price at time of scraping
- `link`: Product link
- `scraped_at`: Timestamp

## 📝 Adding Products

You can add products programmatically:

```python
from database.db_manager import DatabaseManager

db = DatabaseManager("warehouse.db")

# Add a product
product_id = db.add_product(
    name="Laptop",
    sku="LAP001",
    category="Electronics",
    current_stock=5,
    min_stock_level=10,
    expiry_date="2024-12-31"  # Optional
)

# Update stock
db.update_stock(product_id, new_stock=3)

db.close()
```

## 🔧 Configuration Options

Edit `config.env` to customize:

- **Database**: `DB_PATH`
- **Email**: `SMTP_SERVER`, `SMTP_PORT`, `SENDER_EMAIL`, `SENDER_PASSWORD`, `RECIPIENT_EMAIL`
- **Scraper**: `SCRAPER_TIMEOUT`, `SCRAPER_DELAY`, `MAX_RESULTS_PER_VENDOR`
- **AI Agent**: `PRICE_WEIGHT`, `AVAILABILITY_WEIGHT`, `MIN_RELEVANCE_SCORE`
- **Workflow**: `AUTO_RUN_INTERVAL` (seconds)

## ⚠️ Important Notes

1. **Web Scraping**: E-commerce websites may change their HTML structure. The scrapers may need updates if sites change their layout.

2. **Rate Limiting**: The scraper includes delays between requests to avoid being blocked. Adjust `SCRAPER_DELAY` if needed.

3. **Legal Compliance**: Ensure your web scraping activities comply with the terms of service of the websites you're scraping.

4. **Email Security**: Never commit your `config.env` file with real credentials to version control.

## 🛠️ Extending the System

### Adding New E-commerce Sites

1. Add a new method in `scraper/ecommerce_scraper.py`:
   ```python
   def search_new_site(self, product_name: str) -> List[Dict]:
       # Implementation
   ```

2. Update `search_all_vendors()` to include the new site

### Customizing AI Agent

Modify `ai_agent/price_comparator.py` to adjust:
- Price comparison logic
- Relevance scoring
- Vendor selection criteria

## 📄 License

This project is provided as-is for educational and development purposes.

## 🤝 Contributing

Feel free to extend this project with additional features:
- More e-commerce sites
- Advanced price prediction
- Inventory forecasting
- Integration with warehouse management systems

## 📞 Support

For issues or questions, please check the code comments and documentation within each module.

---

**Built with Python 3.10+** 🐍

