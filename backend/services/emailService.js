/**
 * Email Service - Mocked for development
 * Ready for integration with SendGrid, Mailgun, etc.
 */

class EmailService {
  constructor(provider = 'mock') {
    this.provider = provider;
    console.log(`EmailService initialized with provider: ${provider}`);
  }
  
  /**
   * Send order confirmation email
   */
  async sendOrderConfirmation(to_email, orderData) {
    console.log('='.repeat(60));
    console.log('📧 ORDER CONFIRMATION EMAIL');
    console.log(`To: ${to_email}`);
    console.log(`Order ID: ${orderData.order_id}`);
    console.log(`Total Amount: $${orderData.total_amount?.toFixed(2)}`);
    console.log(`Items:`, orderData.items);
    console.log('='.repeat(60));
    
    // TODO: Integrate with SendGrid or Mailgun
    // Example:
    // if (this.provider === 'sendgrid') {
    //   await sgMail.send({ to: to_email, ... });
    // }
    
    return true;
  }
  
  /**
   * Send PDF access link email
   */
  async sendPDFAccessLink(to_email, gameData, accessLink) {
    console.log('='.repeat(60));
    console.log('📧 PDF ACCESS LINK EMAIL');
    console.log(`To: ${to_email}`);
    console.log(`Game: ${gameData.title}`);
    console.log(`Access Link: ${accessLink}`);
    console.log('='.repeat(60));
    
    return true;
  }
  
  /**
   * Send payment receipt email
   */
  async sendPaymentReceipt(to_email, paymentData) {
    console.log('='.repeat(60));
    console.log('📧 PAYMENT RECEIPT EMAIL');
    console.log(`To: ${to_email}`);
    console.log(`Payment ID: ${paymentData.payment_id}`);
    console.log(`Amount: $${paymentData.amount?.toFixed(2)}`);
    console.log(`Status: ${paymentData.status}`);
    console.log('='.repeat(60));
    
    return true;
  }
}

// Singleton instance
const emailService = new EmailService(process.env.EMAIL_PROVIDER || 'mock');

module.exports = emailService;
