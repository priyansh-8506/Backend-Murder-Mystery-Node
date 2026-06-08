const mongoose = require('mongoose');
const { v4: uuidv4 } = require('uuid');

const orderItemSchema = new mongoose.Schema({
  _id: { type: String, default: uuidv4 },
  order_id: { type: String, required: true, ref: 'Order' },
  game_id: { type: String, required: true, ref: 'Game' },
  price: { type: Number, required: true, min: 0 }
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

orderItemSchema.virtual('id').get(function() {
  return this._id;
});

module.exports = mongoose.model('OrderItem', orderItemSchema);
