"""
Email Automation Module
Sends automatic reorder alerts via email.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import logging
from typing import Dict, Optional, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailSender:
    """Handles sending automated reorder alert emails."""
    
    def __init__(self, smtp_server: str = "smtp.gmail.com", smtp_port: int = 587,
                 sender_email: str = None, sender_password: str = None):
        """
        Initialize email sender.
        
        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP server port
            sender_email: Sender email address
            sender_password: Sender email password or app password
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
    
    def create_reorder_email(self, product_name: str, best_price: float,
                            vendor: str, vendor_link: str, 
                            trigger_reason: str = "Low Stock") -> MIMEMultipart:
        """
        Create a reorder alert email.
        
        Args:
            product_name: Name of the product
            best_price: Best price found
            vendor: Vendor name
            vendor_link: Link to purchase
            trigger_reason: Reason for reorder (Low Stock/Expired)
        
        Returns:
            MIMEMultipart email object
        """
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"🛒 Reorder Alert: {product_name}"
        msg['From'] = self.sender_email
        
        # Email body in HTML format
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 20px; border: 1px solid #ddd; }}
                .product-info {{ background-color: white; padding: 15px; margin: 10px 0; border-left: 4px solid #4CAF50; }}
                .price {{ font-size: 24px; color: #4CAF50; font-weight: bold; }}
                .button {{ display: inline-block; padding: 12px 24px; background-color: #4CAF50; color: white; text-decoration: none; border-radius: 5px; margin-top: 10px; }}
                .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
                .alert {{ background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 10px; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>🛒 Warehouse Reorder Alert</h2>
                </div>
                <div class="content">
                    <div class="alert">
                        <strong>⚠️ Action Required:</strong> {trigger_reason}
                    </div>
                    
                    <div class="product-info">
                        <h3>{product_name}</h3>
                        <p><strong>Best Price Found:</strong> <span class="price">₹{best_price:,.2f}</span></p>
                        <p><strong>Recommended Vendor:</strong> {vendor}</p>
                        <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                    
                    <p>
                        <a href="{vendor_link}" class="button">Buy Now</a>
                    </p>
                    
                    <hr style="margin: 20px 0;">
                    
                    <p><strong>Product Details:</strong></p>
                    <ul>
                        <li><strong>Product:</strong> {product_name}</li>
                        <li><strong>Price:</strong> ₹{best_price:,.2f}</li>
                        <li><strong>Vendor:</strong> {vendor}</li>
                        <li><strong>Link:</strong> <a href="{vendor_link}">{vendor_link}</a></li>
                    </ul>
                </div>
                <div class="footer">
                    <p>This is an automated message from Smart Warehouse Reorder Assistant</p>
                    <p>Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Plain text version
        text_body = f"""
        Warehouse Reorder Alert
        =======================
        
        Action Required: {trigger_reason}
        
        Product: {product_name}
        Best Price: ₹{best_price:,.2f}
        Vendor: {vendor}
        Link: {vendor_link}
        
        Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        This is an automated message from Smart Warehouse Reorder Assistant.
        """
        
        # Attach both versions
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        
        msg.attach(part1)
        msg.attach(part2)
        
        return msg
    
    def send_email(self, recipient_email: str, product_name: str, 
                   best_price: float, vendor: str, vendor_link: str,
                   trigger_reason: str = "Low Stock") -> bool:
        """
        Send reorder alert email.
        
        Args:
            recipient_email: Recipient email address
            product_name: Name of the product
            best_price: Best price found
            vendor: Vendor name
            vendor_link: Link to purchase
            trigger_reason: Reason for reorder
        
        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.sender_email or not self.sender_password:
            logger.error("Email credentials not configured")
            return False
        
        try:
            # Create email
            msg = self.create_reorder_email(product_name, best_price, vendor, 
                                          vendor_link, trigger_reason)
            msg['To'] = recipient_email
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def send_bulk_alerts(self, alerts: List[Dict], recipient_email: str) -> int:
        """
        Send multiple reorder alerts in a single email.
        
        Args:
            alerts: List of alert dictionaries
            recipient_email: Recipient email address
        
        Returns:
            Number of alerts included in email
        """
        if not self.sender_email or not self.sender_password:
            logger.error("Email credentials not configured")
            return 0
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🛒 Warehouse Reorder Alerts ({len(alerts)} items)"
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            
            # Create HTML body with all alerts
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
                    .alert-item {{ background-color: white; padding: 15px; margin: 10px 0; border-left: 4px solid #4CAF50; }}
                    .price {{ font-size: 20px; color: #4CAF50; font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>🛒 Warehouse Reorder Alerts</h2>
                        <p>{len(alerts)} items need attention</p>
                    </div>
            """
            
            for alert in alerts:
                html_body += f"""
                    <div class="alert-item">
                        <h3>{alert.get('product_name', 'Unknown')}</h3>
                        <p><strong>Reason:</strong> {alert.get('trigger_reason', 'Low Stock')}</p>
                        <p><strong>Price:</strong> <span class="price">₹{alert.get('best_price', 0):,.2f}</span></p>
                        <p><strong>Vendor:</strong> {alert.get('vendor', 'Unknown')}</p>
                        <p><a href="{alert.get('vendor_link', '#')}">Buy Now</a></p>
                    </div>
                """
            
            html_body += f"""
                    <div style="text-align: center; padding: 20px; color: #666; font-size: 12px;">
                        <p>Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            part = MIMEText(html_body, 'html')
            msg.attach(part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Bulk email sent successfully to {recipient_email} with {len(alerts)} alerts")
            return len(alerts)
            
        except Exception as e:
            logger.error(f"Error sending bulk email: {e}")
            return 0

