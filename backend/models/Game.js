const mongoose = require('mongoose');
const { v4: uuidv4 } = require('uuid');

const gameSchema = new mongoose.Schema({
  _id: { type: String, default: uuidv4 },
  title: { type: String, required: true, trim: true },
  description: { type: String, required: true },
  price: { type: Number, required: true, min: 0 },
  cover_image: { type: String, default: null },
  pdf_file_key: { type: String, default: null },
  created_at: { type: Date, default: Date.now }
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

gameSchema.virtual('id').get(function() {
  return this._id;
});

module.exports = mongoose.model('Game', gameSchema);
