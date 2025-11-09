"""
Streamlit Dashboard UI
Web interface for monitoring warehouse status and reorder alerts.
"""

import streamlit as st
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager
from workflow.main_workflow import WarehouseReorderWorkflow
from config.config import Config


def init_session_state():
    """Initialize session state variables."""
    # Required methods that should exist in DatabaseManager
    required_methods = [
        'get_expired_products_with_links',
        'get_products_needing_reorder_with_links',
        'get_price_history_for_product'
    ]
    
    # Always check and recreate db if methods are missing
    recreate_db = False
    if 'db' not in st.session_state:
        recreate_db = True
    else:
        # Check if all required methods exist
        for method in required_methods:
            if not hasattr(st.session_state.db, method):
                recreate_db = True
                break
    
    if recreate_db:
        # Close old connection if it exists
        if 'db' in st.session_state:
            try:
                st.session_state.db.close()
            except:
                pass
        Config.load_from_file()
        st.session_state.db = DatabaseManager(Config.DB_PATH)
    
    if 'workflow' not in st.session_state:
        Config.load_from_file()
        st.session_state.workflow = WarehouseReorderWorkflow(
            db_path=Config.DB_PATH,
            sender_email=Config.SENDER_EMAIL,
            sender_password=Config.SENDER_PASSWORD,
            recipient_email=Config.RECIPIENT_EMAIL
        )


def main():
    """Main dashboard function."""
    st.set_page_config(
        page_title="Smart Warehouse Reorder Assistant",
        page_icon="🛒",
        layout="wide"
    )
    
    init_session_state()
    
    st.title("🛒 Smart Warehouse Reorder Assistant")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Select Page",
            ["Dashboard", "Expired Products", "Products", "Reorder Logs", "Run Workflow", "Settings"]
        )
        
        st.markdown("---")
        st.header("Quick Actions")
        if st.button("🔄 Refresh Data"):
            st.rerun()
        
        if st.button("▶️ Run Reorder Check"):
            with st.spinner("Running reorder workflow..."):
                results = st.session_state.workflow.run_workflow()
                st.success(f"Processed {results.get('successful', 0)} products")
                st.rerun()
    
    # Main content based on selected page
    if page == "Dashboard":
        show_dashboard()
    elif page == "Expired Products":
        show_expired_products()
    elif page == "Products":
        show_products()
    elif page == "Reorder Logs":
        show_reorder_logs()
    elif page == "Run Workflow":
        show_workflow_page()
    elif page == "Settings":
        show_settings()


def show_dashboard():
    """Display main dashboard."""
    st.header("📊 Dashboard Overview")
    
    db = st.session_state.db
    
    # Get statistics
    all_products = db.get_all_products()
    low_stock = db.get_low_stock_products()
    expired = db.get_expired_products()
    needing_reorder = db.get_products_needing_reorder()
    recent_logs = db.get_reorder_logs(limit=10)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Products", len(all_products))
    
    with col2:
        st.metric("Low Stock", len(low_stock), delta=f"-{len(low_stock)}")
    
    with col3:
        st.metric("Expired", len(expired), delta=f"-{len(expired)}")
    
    with col4:
        st.metric("Need Reorder", len(needing_reorder), delta=f"-{len(needing_reorder)}")
    
    st.markdown("---")
    
    # Products needing reorder
    st.subheader("⚠️ Products Needing Reorder")
    if needing_reorder:
        # Check if method exists, if not recreate db instance
        if not hasattr(db, 'get_products_needing_reorder_with_links'):
            try:
                db.close()
            except:
                pass
            Config.load_from_file()
            db = DatabaseManager(Config.DB_PATH)
            st.session_state.db = db
            st.rerun()
        
        # Get products with links
        try:
            needing_reorder_with_links = db.get_products_needing_reorder_with_links()
        except Exception as e:
            st.error(f"Error loading products with links: {str(e)}")
            # Fallback to products without links
            needing_reorder_with_links = needing_reorder
        
        for product in needing_reorder_with_links:
            # Determine reason
            reason = "Low Stock"
            if product.get('expiry_date'):
                from datetime import datetime
                expiry_date = datetime.strptime(product.get('expiry_date'), '%Y-%m-%d').date()
                if expiry_date <= datetime.now().date():
                    reason = "Expired"
            
            with st.expander(f"🔴 {product['name']} (SKU: {product.get('sku', 'N/A')}) - {reason}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Current Stock:** {product['current_stock']}")
                    st.write(f"**Min Level:** {product['min_stock_level']}")
                    if product.get('expiry_date'):
                        st.write(f"**Expiry:** {product['expiry_date']}")
                with col2:
                    st.write(f"**Category:** {product.get('category', 'N/A')}")
                    if product.get('vendor_link'):
                        st.write(f"**Best Vendor:** {product.get('best_vendor', 'N/A')}")
                        if product.get('best_price'):
                            st.write(f"**Best Price:** ₹{product['best_price']:.2f}")
                        st.markdown(f"**[🔗 Purchase Link]({product['vendor_link']})**")
                    else:
                        st.info("No link available yet")
                with col3:
                    if st.button(f"Process {product['name']}", key=f"process_{product['id']}"):
                        with st.spinner("Processing..."):
                            result = st.session_state.workflow.run_single_product(product['id'])
                            if result.get('success'):
                                st.success("✅ Processed successfully!")
                            else:
                                st.error(f"❌ Error: {result.get('message', 'Unknown error')}")
                            st.rerun()
                
                # Show price history if available
                price_history = db.get_price_history_for_product(product['id'])
                if price_history:
                    st.markdown("---")
                    st.subheader("📊 Available Purchase Links")
                    for history in price_history:
                        if history.get('link'):
                            col_a, col_b, col_c = st.columns([2, 1, 1])
                            with col_a:
                                st.markdown(f"**{history.get('vendor', 'Unknown')}**")
                            with col_b:
                                st.write(f"₹{history.get('price', 0):.2f}")
                            with col_c:
                                st.markdown(f"[🔗 Open Link]({history['link']})")
    else:
        st.success("✅ No products need reordering!")
    
    st.markdown("---")
    
    # Recent activity
    st.subheader("📋 Recent Reorder Activity")
    if recent_logs:
        for log in recent_logs[:5]:
            st.write(f"**{log['product_name']}** - "
                    f"₹{log['best_price']:.2f} from {log['best_vendor']} "
                    f"({log['trigger_reason']}) - "
                    f"{'✅ Email Sent' if log['email_sent'] else '❌ No Email'}")
    else:
        st.info("No recent reorder activity")


def show_expired_products():
    """Display expired products with their purchase links."""
    st.header("⏰ Expired Products with Links")
    
    db = st.session_state.db
    
    # Check if method exists, if not recreate db instance
    if not hasattr(db, 'get_expired_products_with_links'):
        st.warning("⚠️ Reloading database connection...")
        try:
            db.close()
        except:
            pass
        Config.load_from_file()
        db = DatabaseManager(Config.DB_PATH)
        st.session_state.db = db
        st.rerun()
    
    try:
        expired_products = db.get_expired_products_with_links()
    except Exception as e:
        st.error(f"Error loading expired products: {str(e)}")
        st.info("Please refresh the page or restart the dashboard.")
        return
    
    if expired_products:
        st.write(f"Found **{len(expired_products)}** expired product(s)")
        st.markdown("---")
        
        for product in expired_products:
            with st.expander(f"🔴 {product['name']} (SKU: {product.get('sku', 'N/A')}) - Expired: {product.get('expiry_date', 'N/A')}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Product ID:** {product['id']}")
                    st.write(f"**Category:** {product.get('category', 'N/A')}")
                    st.write(f"**Current Stock:** {product['current_stock']}")
                    st.write(f"**Min Stock Level:** {product['min_stock_level']}")
                    st.write(f"**Expiry Date:** {product.get('expiry_date', 'N/A')}")
                
                with col2:
                    if product.get('vendor_link'):
                        st.write(f"**Best Vendor:** {product.get('best_vendor', 'N/A')}")
                        st.write(f"**Best Price:** ₹{product.get('best_price', 0):.2f}" if product.get('best_price') else "**Best Price:** N/A")
                        st.write(f"**Last Processed:** {product.get('last_processed', 'Never')}")
                        st.markdown(f"**[🔗 Purchase Link]({product['vendor_link']})**")
                    else:
                        st.warning("⚠️ No purchase link available. Process this product to get links.")
                        if st.button(f"Process {product['name']}", key=f"process_expired_{product['id']}"):
                            with st.spinner("Processing product to find links..."):
                                result = st.session_state.workflow.run_single_product(product['id'])
                                if result.get('success'):
                                    best_deal = result.get('best_deal', {})
                                    if best_deal.get('link'):
                                        st.success(f"✅ Found! Best price: ₹{best_deal.get('price', 0):.2f} from {best_deal.get('vendor', 'Unknown')}")
                                    else:
                                        st.warning("⚠️ Processing completed but no products found on e-commerce sites.")
                                        st.info("💡 **Note:** E-commerce sites may have changed their structure or are blocking automated requests. The scraper may need updates.")
                                    # Force refresh to show links
                                    st.rerun()
                                else:
                                    error_msg = result.get('message', 'Unknown error')
                                    st.error(f"❌ Error: {error_msg}")
                                    if "No products found" in error_msg or "No suitable products" in error_msg:
                                        st.info("""
                                        **Possible reasons:**
                                        - E-commerce sites may have changed their HTML structure
                                        - Sites may be blocking automated requests
                                        - Product name might not match search results
                                        - Network connectivity issues
                                        
                                        **You can manually add links:** Check the "Reorder Logs" page to see if any data was saved.
                                        """)
                
                # Always show price history if available (even if vendor_link is not set)
                price_history = db.get_price_history_for_product(product['id'])
                if price_history and any(h.get('link') for h in price_history):
                    st.markdown("---")
                    st.subheader("📊 Available Purchase Links")
                    for history in price_history:
                        if history.get('link'):
                            col_a, col_b, col_c = st.columns([2, 1, 1])
                            with col_a:
                                st.markdown(f"**{history.get('vendor', 'Unknown')}**")
                            with col_b:
                                st.write(f"₹{history.get('price', 0):.2f}")
                            with col_c:
                                st.markdown(f"[🔗 Open Link]({history['link']})")
                
                # Also check reorder logs to show if processing happened
                cursor = db.conn.cursor()
                cursor.execute("""
                    SELECT vendor_link, best_vendor, best_price, created_at
                    FROM reorder_logs
                    WHERE product_id = ?
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (product['id'],))
                recent_log = cursor.fetchone()
                if recent_log and recent_log[0]:  # If vendor_link exists
                    st.markdown("---")
                    st.info("💡 **Tip:** If you just processed this product, refresh the page (click '🔄 Refresh Data' in sidebar) to see the updated links.")
    else:
        st.success("✅ No expired products found!")


def show_products():
    """Display products page."""
    st.header("📦 Products")
    
    db = st.session_state.db
    products = db.get_all_products()
    
    if products:
        # Search and filter
        search_term = st.text_input("🔍 Search products", "")
        filtered_products = [p for p in products if search_term.lower() in p['name'].lower()] if search_term else products
        
        st.write(f"Showing {len(filtered_products)} of {len(products)} products")
        
        # Display products in a table
        import pandas as pd
        df = pd.DataFrame(filtered_products)
        st.dataframe(df[['id', 'name', 'sku', 'current_stock', 'min_stock_level', 'expiry_date']], 
                    use_container_width=True)
    else:
        st.info("No products in database. Add products using the database manager.")


def show_reorder_logs():
    """Display reorder logs page."""
    st.header("📋 Reorder Logs")
    
    db = st.session_state.db
    logs = db.get_reorder_logs(limit=100)
    
    if logs:
        import pandas as pd
        df = pd.DataFrame(logs)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No reorder logs yet.")


def show_workflow_page():
    """Display workflow execution page."""
    st.header("⚙️ Run Workflow")
    
    st.write("Execute the reorder workflow manually")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("▶️ Run Full Workflow", type="primary"):
            with st.spinner("Running workflow..."):
                results = st.session_state.workflow.run_workflow()
                st.success("Workflow completed!")
                st.json(results)
    
    with col2:
        product_id = st.number_input("Process Single Product (ID)", min_value=1, value=1)
        if st.button("▶️ Process Product"):
            with st.spinner("Processing product..."):
                result = st.session_state.workflow.run_single_product(int(product_id))
                st.json(result)


def show_settings():
    """Display settings page."""
    st.header("⚙️ Settings")
    
    st.subheader("Email Configuration")
    st.write(f"SMTP Server: {Config.SMTP_SERVER}")
    st.write(f"SMTP Port: {Config.SMTP_PORT}")
    st.write(f"Sender Email: {Config.SENDER_EMAIL if Config.SENDER_EMAIL else 'Not configured'}")
    st.write(f"Recipient Email: {Config.RECIPIENT_EMAIL if Config.RECIPIENT_EMAIL else 'Not configured'}")
    
    st.info("💡 Configure email settings in config.env file")


if __name__ == "__main__":
    main()

