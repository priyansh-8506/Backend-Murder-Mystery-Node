const express = require('express');
const multer = require('multer');
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const router = express.Router();
const { 
  checkAccess, 
  downloadPDF, 
  uploadPDF,
  PDF_STORAGE_DIR
} = require('../controllers/pdfController');
const { authenticate, requireAdmin } = require('../middleware/auth');

// Configure multer for PDF uploads
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, PDF_STORAGE_DIR);
  },
  filename: (req, file, cb) => {
    const uniqueName = `${uuidv4()}_${file.originalname}`;
    cb(null, uniqueName);
  }
});

const upload = multer({ 
  storage,
  fileFilter: (req, file, cb) => {
    if (file.mimetype === 'application/pdf' || file.originalname.toLowerCase().endsWith('.pdf')) {
      cb(null, true);
    } else {
      cb(new Error('Only PDF files are allowed'));
    }
  },
  limits: { fileSize: 50 * 1024 * 1024 } // 50MB
});

// User routes
router.get('/access/:game_id', authenticate, checkAccess);
router.get('/download/:game_id', authenticate, downloadPDF);

// Admin route
router.post('/upload', authenticate, requireAdmin, upload.single('file'), uploadPDF);

module.exports = router;
