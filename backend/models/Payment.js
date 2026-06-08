const mongoose = require('mongoose');
const { v4: uuidv4 } = require('uuid');

const paymentSchema = new mongoose.Schema({
  _id: { type: String, default: uuidv4 },
  order_id: { type: String, required: true, ref: 'Order' },
  gateway: { 
    type: String, 
    enum: ['stripe', 'paypal'],
    required: true 
  },
  transaction_id: { type: String, default: null },
  amount: { type: Number, required: true, min: 0 },
  status: { 
    type: String, 
    enum: ['pending', 'paid', 'failed', 'refunded'],
    default: 'pending'
  },
  paid_at: { type: Date, default: null }
}, {
  _id: false,
  versionKey: false,
  toJSON: { 
    transform: (doc, ret) => {
      ret.id = ret._id;
      delete ret._id;
      return ret;
    }
  }
});

paymentSchema.virtual('id').get(function() {
  return this._id;
});

module.exports = mongoose.model('Payment', paymentSchema);
