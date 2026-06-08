const express = require('express');
const router = express.Router();
const { 
  createPaymentIntent, 
  confirmPayment, 
  webhook 
} = require('../controllers/paymentController');
const { authenticate } = require('../middleware/auth');

// Webhook (no auth, uses raw body)
router.post('/webhook', express.raw({ type: 'application/json' }), webhook);

// Authenticated routes
router.post('/create-intent', authenticate, createPaymentIntent);
router.post('/confirm/:payment_id', authenticate, confirmPayment);

module.exports = router;
