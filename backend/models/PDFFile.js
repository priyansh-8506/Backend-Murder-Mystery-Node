const mongoose = require('mongoose');
const { v4: uuidv4 } = require('uuid');

const pdfFileSchema = new mongoose.Schema({
  _id: { type: String, default: uuidv4 },
  file_name: { type: String, required: true },
  file_key: { type: String, required: true, unique: true },
  file_url: { type: String, default: null },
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

pdfFileSchema.virtual('id').get(function() {
  return this._id;
});

module.exports = mongoose.model('PDFFile', pdfFileSchema);
