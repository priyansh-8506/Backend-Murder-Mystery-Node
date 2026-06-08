const Game = require('../models/Game');

/**
 * List all games (public)
 * GET /api/games
 */
const listGames = async (req, res) => {
  try {
    const skip = parseInt(req.query.skip) || 0;
    const limit = parseInt(req.query.limit) || 100;
    
    const games = await Game.find({})
      .skip(skip)
      .limit(limit)
      .sort({ created_at: -1 });
    
    res.json(games);
  } catch (error) {
    console.error('List games error:', error);
    res.status(500).json({
      error: 'Failed to fetch games',
      message: error.message
    });
  }
};

/**
 * Get game details (public)
 * GET /api/games/:id
 */
const getGame = async (req, res) => {
  try {
    const game = await Game.findById(req.params.id);
    
    if (!game) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Game not found'
      });
    }
    
    res.json(game);
  } catch (error) {
    console.error('Get game error:', error);
    res.status(500).json({
      error: 'Failed to fetch game',
      message: error.message
    });
  }
};

/**
 * Create game (admin only)
 * POST /api/games
 */
const createGame = async (req, res) => {
  try {
    const { title, description, price, cover_image, pdf_file_key } = req.body;
    
    if (!title || !description || !price) {
      return res.status(400).json({
        error: 'Missing required fields',
        message: 'Title, description, and price are required'
      });
    }
    
    if (price <= 0) {
      return res.status(400).json({
        error: 'Invalid price',
        message: 'Price must be greater than 0'
      });
    }
    
    const game = await Game.create({
      title,
      description,
      price,
      cover_image,
      pdf_file_key
    });
    
    res.status(201).json(game);
  } catch (error) {
    console.error('Create game error:', error);
    res.status(500).json({
      error: 'Failed to create game',
      message: error.message
    });
  }
};

/**
 * Update game (admin only)
 * PUT /api/games/:id
 */
const updateGame = async (req, res) => {
  try {
    const updates = req.body;
    
    // Remove undefined fields
    Object.keys(updates).forEach(key => 
      updates[key] === undefined && delete updates[key]
    );
    
    const game = await Game.findByIdAndUpdate(
      req.params.id,
      updates,
      { new: true, runValidators: true }
    );
    
    if (!game) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Game not found'
      });
    }
    
    res.json(game);
  } catch (error) {
    console.error('Update game error:', error);
    res.status(500).json({
      error: 'Failed to update game',
      message: error.message
    });
  }
};

/**
 * Delete game (admin only)
 * DELETE /api/games/:id
 */
const deleteGame = async (req, res) => {
  try {
    const game = await Game.findByIdAndDelete(req.params.id);
    
    if (!game) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Game not found'
      });
    }
    
    res.status(204).send();
  } catch (error) {
    console.error('Delete game error:', error);
    res.status(500).json({
      error: 'Failed to delete game',
      message: error.message
    });
  }
};

module.exports = {
  listGames,
  getGame,
  createGame,
  updateGame,
  deleteGame
};
