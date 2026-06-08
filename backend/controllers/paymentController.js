const Stripe = require('stripe');
const Order = require('../models/Order');
const Payment = require('../models/Payment');
const emailService = require('../services/emailService');
require('dotenv').config();

const stripe = Stripe(process.env.STRIPE_SECRET_KEY || 'sk_test_dummy_key');

/**
 * Create payment intent
 * POST /api/payments/create-intent
 */
const createPaymentIntent = async (req, res) => {
  try {
    const { order_id, gateway } = req.body;
    
    if (!order_id || !gateway) {
      return res.status(400).json({
        error: 'Missing fields',
        message: 'order_id and gateway are required'
      });
    }
    
    // Fetch order
    const order = await Order.findById(order_id);
    if (!order) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Order not found'
      });
    }
    
    // Check ownership
    if (order.user_id !== req.user._id) {
      return res.status(403).json({
        error: 'Forbidden',
        message: 'Not authorized to pay for this order'
      });
    }
    
    // Check if already paid
    if (order.payment_status === 'paid') {
      return res.status(400).json({
        error: 'Already paid',
        message: 'This order has already been paid'
      });
    }
    
    // Create payment record
    const payment = await Payment.create({
      order_id,
      gateway,
      amount: order.total_amount,
      status: 'pending'
    });
    
    // Create Stripe payment intent
    try {
      const intent = await stripe.paymentIntents.create({
        amount: Math.round(order.total_amount * 100), // Convert to cents
        currency: 'usd',
        metadata: {
          order_id,
          payment_id: payment._id,
          user_id: req.user._id
        }
      });
      
      // Update payment with transaction ID
      payment.transaction_id = intent.id;
      await payment.save();
      
      res.json({
        client_secret: intent.client_secret,
        payment_id: payment._id,
        amount: order.total_amount
      });
    } catch (stripeError) {
      // Update payment as failed
      payment.status = 'failed';
      await payment.save();
      
      return res.status(400).json({
        error: 'Payment failed',
        message: stripeError.message
      });
    }
  } catch (error) {
    console.error('Create payment intent error:', error);
    res.status(500).json({
      error: 'Failed to create payment intent',
      message: error.message
    });
  }
};

/**
 * Confirm payment
 * POST /api/payments/confirm/:payment_id
 */
const confirmPayment = async (req, res) => {
  try {
    const payment = await Payment.findById(req.params.payment_id);
    
    if (!payment) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Payment not found'
      });
    }
    
    // Verify order ownership
    const order = await Order.findById(payment.order_id);
    if (!order || order.user_id !== req.user._id) {
      return res.status(403).json({
        error: 'Forbidden',
        message: 'Not authorized'
      });
    }
    
    // Update payment
    payment.status = 'paid';
    payment.paid_at = new Date();
    await payment.save();
    
    // Update order
    order.payment_status = 'paid';
    order.order_status = 'completed';
    await order.save();
    
    // Send receipt email (mocked)
    await emailService.sendPaymentReceipt(req.user.email, {
      payment_id: payment._id,
      amount: payment.amount,
      status: 'paid'
    });
    
    res.json({
      message: 'Payment confirmed successfully',
      payment_id: payment._id,
      order_id: order._id
    });
  } catch (error) {
    console.error('Confirm payment error:', error);
    res.status(500).json({
      error: 'Failed to confirm payment',
      message: error.message
    });
  }
};

/**
 * Stripe webhook handler
 * POST /api/payments/webhook
 */
const webhook = async (req, res) => {
  try {
    const sig = req.headers['stripe-signature'];
    const webhookSecret = process.env.STRIPE_WEBHOOK_SECRET;
    
    let event;
    
    try {
      if (webhookSecret) {
        event = stripe.webhooks.constructEvent(req.body, sig, webhookSecret);
      } else {
        // For testing without webhook secret
        event = JSON.parse(req.body.toString());
      }
    } catch (err) {
      return res.status(400).json({
        error: 'Webhook error',
        message: err.message
      });
    }
    
    // Handle event
    if (event.type === 'payment_intent.succeeded') {
      const intent = event.data.object;
      const { payment_id, order_id } = intent.metadata;
      
      if (payment_id) {
        await Payment.findByIdAndUpdate(payment_id, {
          status: 'paid',
          paid_at: new Date()
        });
      }
      
      if (order_id) {
        await Order.findByIdAndUpdate(order_id, {
          payment_status: 'paid',
          order_status: 'completed'
        });
      }
    } else if (event.type === 'payment_intent.payment_failed') {
      const intent = event.data.object;
      const { payment_id } = intent.metadata;
      
      if (payment_id) {
        await Payment.findByIdAndUpdate(payment_id, { status: 'failed' });
      }
    }
    
    res.json({ status: 'success' });
  } catch (error) {
    console.error('Webhook error:', error);
    res.status(500).json({
      error: 'Webhook failed',
      message: error.message
    });
  }
};

module.exports = {
  createPaymentIntent,
  confirmPayment,
  webhook
};
