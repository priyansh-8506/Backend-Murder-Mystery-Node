const mongoose = require('mongoose');
const { v4: uuidv4 } = require('uuid');

const pdfAccessLogSchema = new mongoose.Schema({
  _id: { type: String, default: uuidv4 },
  order_id: { type: String, default: '' },
  game_id: { type: String, required: true, ref: 'Game' },
  user_id: { type: String, required: true, ref: 'User' },
  accessed_at: { type: Date, default: Date.now },
  ip_address: { type: String, default: null }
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

pdfAccessLogSchema.virtual('id').get(function() {
  return this._id;
});

module.exports = mongoose.model('PDFAccessLog', pdfAccessLogSchema);
