import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class EmailService:
    """
    Email service for sending transactional emails.
    Currently mocked - logs emails to console.
    Can be extended to integrate with SendGrid, Mailgun, etc.
    """
    
    def __init__(self, provider: str = "mock"):
        self.provider = provider
        logger.info(f"EmailService initialized with provider: {provider}")
    
    async def send_order_confirmation(self, to_email: str, order_data: Dict[Any, Any]) -> bool:
        """
        Send order confirmation email.
        
        Args:
            to_email: Recipient email address
            order_data: Order information
        
        Returns:
            bool: True if email sent successfully
        """
        logger.info("=" * 60)
        logger.info("ORDER CONFIRMATION EMAIL")
        logger.info(f"To: {to_email}")
        logger.info(f"Order ID: {order_data.get('order_id')}")
        logger.info(f"Total Amount: ${order_data.get('total_amount', 0):.2f}")
        logger.info(f"Items: {order_data.get('items', [])}")
        logger.info("=" * 60)
        
        # In production, integrate with SendGrid or Mailgun here
        # Example:
        # if self.provider == "sendgrid":
        #     return await self._send_via_sendgrid(to_email, subject, html_content)
        
        return True
    
    async def send_pdf_access_link(self, to_email: str, game_data: Dict[Any, Any], access_link: str) -> bool:
        """
        Send PDF access link email.
        
        Args:
            to_email: Recipient email address
            game_data: Game information
            access_link: Link to download PDF
        
        Returns:
            bool: True if email sent successfully
        """
        logger.info("=" * 60)
        logger.info("PDF ACCESS LINK EMAIL")
        logger.info(f"To: {to_email}")
        logger.info(f"Game: {game_data.get('title')}")
        logger.info(f"Access Link: {access_link}")
        logger.info("=" * 60)
        
        # In production, integrate with SendGrid or Mailgun here
        
        return True
    
    async def send_payment_receipt(self, to_email: str, payment_data: Dict[Any, Any]) -> bool:
        """
        Send payment receipt email.
        
        Args:
            to_email: Recipient email address
            payment_data: Payment information
        
        Returns:
            bool: True if email sent successfully
        """
        logger.info("=" * 60)
        logger.info("PAYMENT RECEIPT EMAIL")
        logger.info(f"To: {to_email}")
        logger.info(f"Payment ID: {payment_data.get('payment_id')}")
        logger.info(f"Amount: ${payment_data.get('amount', 0):.2f}")
        logger.info(f"Status: {payment_data.get('status')}")
        logger.info("=" * 60)
        
        # In production, integrate with SendGrid or Mailgun here
        
        return True


# Singleton instance
email_service = EmailService(provider="mock")
