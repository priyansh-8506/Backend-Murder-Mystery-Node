const path = require('path');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid');
const Game = require('../models/Game');
const Order = require('../models/Order');
const OrderItem = require('../models/OrderItem');
const PDFFile = require('../models/PDFFile');
const PDFAccessLog = require('../models/PDFAccessLog');
const emailService = require('../services/emailService');

const PDF_STORAGE_DIR = path.join(__dirname, '../pdf_storage');

// Ensure storage directory exists
if (!fs.existsSync(PDF_STORAGE_DIR)) {
  fs.mkdirSync(PDF_STORAGE_DIR, { recursive: true });
}

/**
 * Check if user has access to a game's PDF
 * Returns true if user has a paid order for this game
 */
const checkPDFAccess = async (userId, gameId) => {
  // Find user's paid orders
  const paidOrders = await Order.find({
    user_id: userId,
    payment_status: 'paid'
  });
  
  // Check if any order contains this game
  for (const order of paidOrders) {
    const orderItem = await OrderItem.findOne({
      order_id: order._id,
      game_id: gameId
    });
    
    if (orderItem) {
      return { hasAccess: true, orderId: order._id };
    }
  }
  
  return { hasAccess: false, orderId: null };
};

/**
 * Check PDF access for current user
 * GET /api/pdf/access/:game_id
 */
const checkAccess = async (req, res) => {
  try {
    const { game_id } = req.params;
    
    // Check if game exists
    const game = await Game.findById(game_id);
    if (!game) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Game not found'
      });
    }
    
    const { hasAccess } = await checkPDFAccess(req.user._id, game_id);
    
    res.json({
      has_access: hasAccess,
      game_id,
      game_title: game.title
    });
  } catch (error) {
    console.error('Check PDF access error:', error);
    res.status(500).json({
      error: 'Failed to check access',
      message: error.message
    });
  }
};

/**
 * Download PDF
 * GET /api/pdf/download/:game_id
 */
const downloadPDF = async (req, res) => {
  try {
    const { game_id } = req.params;
    
    // Check if game exists
    const game = await Game.findById(game_id);
    if (!game) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Game not found'
      });
    }
    
    // Check access
    const { hasAccess, orderId } = await checkPDFAccess(req.user._id, game_id);
    if (!hasAccess) {
      return res.status(403).json({
        error: 'Access Denied',
        message: 'You must purchase this game before downloading the PDF'
      });
    }
    
    // Check if PDF exists for this game
    if (!game.pdf_file_key) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'PDF file not available for this game'
      });
    }
    
    const pdfFile = await PDFFile.findOne({ file_key: game.pdf_file_key });
    if (!pdfFile) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'PDF file metadata not found'
      });
    }
    
    // Log access
    await PDFAccessLog.create({
      order_id: orderId || '',
      game_id,
      user_id: req.user._id,
      ip_address: req.ip || req.connection.remoteAddress
    });
    
    // Send file
    const filePath = path.join(PDF_STORAGE_DIR, pdfFile.file_key);
    if (!fs.existsSync(filePath)) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'PDF file not found on server'
      });
    }
    
    res.download(filePath, pdfFile.file_name);
  } catch (error) {
    console.error('Download PDF error:', error);
    res.status(500).json({
      error: 'Failed to download PDF',
      message: error.message
    });
  }
};

/**
 * Upload PDF (admin only)
 * POST /api/pdf/upload
 */
const uploadPDF = async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({
        error: 'No file uploaded',
        message: 'Please upload a PDF file'
      });
    }
    
    // Validate file type
    if (!req.file.originalname.toLowerCase().endsWith('.pdf')) {
      // Delete uploaded file
      fs.unlinkSync(req.file.path);
      return res.status(400).json({
        error: 'Invalid file type',
        message: 'Only PDF files are allowed'
      });
    }
    
    const { game_id } = req.body;
    
    // Create PDF file record
    const pdfFile = await PDFFile.create({
      file_name: req.file.originalname,
      file_key: req.file.filename,
      file_url: null
    });
    
    // If game_id provided, link PDF to game
    if (game_id) {
      const game = await Game.findById(game_id);
      if (game) {
        game.pdf_file_key = req.file.filename;
        await game.save();
      }
    }
    
    res.status(201).json({
      message: 'PDF uploaded successfully',
      file_key: req.file.filename,
      file_name: req.file.originalname,
      pdf_id: pdfFile._id
    });
  } catch (error) {
    console.error('Upload PDF error:', error);
    res.status(500).json({
      error: 'Failed to upload PDF',
      message: error.message
    });
  }
};

module.exports = {
  checkAccess,
  downloadPDF,
  uploadPDF,
  PDF_STORAGE_DIR
};
