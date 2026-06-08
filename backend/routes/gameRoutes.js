const express = require('express');
const router = express.Router();
const { 
  listGames, 
  getGame, 
  createGame, 
  updateGame, 
  deleteGame 
} = require('../controllers/gameController');
const { authenticate, requireAdmin } = require('../middleware/auth');

// Public routes
router.get('/', listGames);
router.get('/:id', getGame);

// Admin routes
router.post('/', authenticate, requireAdmin, createGame);
router.put('/:id', authenticate, requireAdmin, updateGame);
router.delete('/:id', authenticate, requireAdmin, deleteGame);

module.exports = router;
