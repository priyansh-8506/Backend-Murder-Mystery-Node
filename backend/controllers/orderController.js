const Order = require('../models/Order');
const OrderItem = require('../models/OrderItem');
const Game = require('../models/Game');
const emailService = require('../services/emailService');

/**
 * Create new order
 * POST /api/orders
 */
const createOrder = async (req, res) => {
  try {
    const { game_ids } = req.body;
    
    if (!game_ids || !Array.isArray(game_ids) || game_ids.length === 0) {
      return res.status(400).json({
        error: 'Invalid request',
        message: 'game_ids array is required and must not be empty'
      });
    }
    
    // Validate all games exist and calculate total
    let total_amount = 0;
    const games = [];
    
    for (const game_id of game_ids) {
      const game = await Game.findById(game_id);
      if (!game) {
        return res.status(404).json({
          error: 'Game not found',
          message: `Game with id ${game_id} not found`
        });
      }
      games.push(game);
      total_amount += game.price;
    }
    
    // Create order
    const order = await Order.create({
      user_id: req.user._id,
      total_amount,
      payment_status: 'pending',
      order_status: 'pending'
    });
    
    // Create order items
    const orderItems = [];
    for (const game of games) {
      const item = await OrderItem.create({
        order_id: order._id,
        game_id: game._id,
        price: game.price
      });
      orderItems.push(item);
    }
    
    // Send order confirmation email (mocked)
    await emailService.sendOrderConfirmation(req.user.email, {
      order_id: order._id,
      total_amount,
      items: games.map(g => ({ title: g.title, price: g.price }))
    });
    
    res.status(201).json({
      ...order.toJSON(),
      items: orderItems.map(item => item.toJSON())
    });
  } catch (error) {
    console.error('Create order error:', error);
    res.status(500).json({
      error: 'Failed to create order',
      message: error.message
    });
  }
};

/**
 * Get user's orders
 * GET /api/orders
 */
const getUserOrders = async (req, res) => {
  try {
    const orders = await Order.find({ user_id: req.user._id })
      .sort({ created_at: -1 });
    
    // Fetch items for each order
    const ordersWithItems = await Promise.all(
      orders.map(async (order) => {
        const items = await OrderItem.find({ order_id: order._id });
        return {
          ...order.toJSON(),
          items: items.map(item => item.toJSON())
        };
      })
    );
    
    res.json(ordersWithItems);
  } catch (error) {
    console.error('Get orders error:', error);
    res.status(500).json({
      error: 'Failed to fetch orders',
      message: error.message
    });
  }
};

/**
 * Get specific order details
 * GET /api/orders/:id
 */
const getOrder = async (req, res) => {
  try {
    const order = await Order.findById(req.params.id);
    
    if (!order) {
      return res.status(404).json({
        error: 'Not Found',
        message: 'Order not found'
      });
    }
    
    // Check ownership
    if (order.user_id !== req.user._id && req.user.role !== 'admin') {
      return res.status(403).json({
        error: 'Forbidden',
        message: 'Not authorized to view this order'
      });
    }
    
    // Fetch items
    const items = await OrderItem.find({ order_id: order._id });
    
    res.json({
      ...order.toJSON(),
      items: items.map(item => item.toJSON())
    });
  } catch (error) {
    console.error('Get order error:', error);
    res.status(500).json({
      error: 'Failed to fetch order',
      message: error.message
    });
  }
};

module.exports = {
  createOrder,
  getUserOrders,
  getOrder
};
