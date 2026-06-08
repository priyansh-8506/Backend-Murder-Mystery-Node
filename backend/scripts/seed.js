const mongoose = require('mongoose');
require('dotenv').config();

const connectDB = require('../config/database');
const User = require('../models/User');
const Game = require('../models/Game');
const Order = require('../models/Order');
const OrderItem = require('../models/OrderItem');
const Payment = require('../models/Payment');
const PDFFile = require('../models/PDFFile');
const PDFAccessLog = require('../models/PDFAccessLog');
const { hashPassword } = require('../utils/auth');

const seedDatabase = async () => {
  try {
    console.log('🌱 Starting database seeding...\n');
    
    // Connect to database
    await connectDB();
    
    // Clear existing data
    console.log('🗑️  Clearing existing data...');
    await User.deleteMany({});
    await Game.deleteMany({});
    await Order.deleteMany({});
    await OrderItem.deleteMany({});
    await Payment.deleteMany({});
    await PDFFile.deleteMany({});
    await PDFAccessLog.deleteMany({});
    console.log('✓ Database cleared\n');
    
    // Create admin user
    console.log('👤 Creating admin user...');
    const adminPassword = 'admin123';
    const admin = await User.create({
      name: 'Admin User',
      email: 'admin@murdermystery.com',
      password_hash: await hashPassword(adminPassword),
      role: 'admin'
    });
    console.log(`✓ Admin user created: ${admin.email} / ${adminPassword}\n`);
    
    // Create test user
    console.log('👤 Creating test user...');
    const userPassword = 'user123';
    const testUser = await User.create({
      name: 'Test User',
      email: 'user@test.com',
      password_hash: await hashPassword(userPassword),
      role: 'user'
    });
    console.log(`✓ Test user created: ${testUser.email} / ${userPassword}\n`);
    
    // Create sample games
    console.log('🎮 Creating sample games...');
    const games = [
      {
        title: 'Murder at the Mansion',
        description: 'A thrilling murder mystery set in a Victorian mansion. Someone has killed Lord Blackwood during his birthday party. Can you find the killer among the guests?',
        price: 29.99,
        cover_image: 'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=500'
      },
      {
        title: 'Death on the Orient Express',
        description: 'A classic murder mystery on a luxury train. A wealthy passenger is found dead. Everyone is a suspect!',
        price: 34.99,
        cover_image: 'https://images.unsplash.com/photo-1474487548417-781cb71495f3?w=500'
      },
      {
        title: 'The Poisoned Chalice',
        description: 'Medieval mystery at a royal feast. The king\'s advisor has been poisoned. Solve the mystery before the kingdom falls into chaos.',
        price: 24.99,
        cover_image: 'https://images.unsplash.com/photo-1532012197267-da84d127e765?w=500'
      },
      {
        title: 'Casino Royale Mystery',
        description: 'High-stakes murder at an exclusive casino. A professional gambler is found dead. Was it revenge or something more sinister?',
        price: 39.99,
        cover_image: 'https://images.unsplash.com/photo-1596838132731-3301c3fd4317?w=500'
      },
      {
        title: 'The Haunted Hotel',
        description: 'A spine-chilling mystery at an old hotel. Guests are disappearing one by one. Uncover the truth before you\'re next!',
        price: 27.99,
        cover_image: 'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=500'
      }
    ];
    
    for (const gameData of games) {
      const game = await Game.create(gameData);
      console.log(`✓ Game created: ${game.title} - $${game.price}`);
    }
    
    console.log('\n' + '='.repeat(60));
    console.log('✅ Database seeding completed successfully!');
    console.log('='.repeat(60));
    console.log('\n📋 Test Credentials:');
    console.log(`   Admin: admin@murdermystery.com / admin123`);
    console.log(`   User:  user@test.com / user123`);
    console.log('='.repeat(60));
    
    process.exit(0);
  } catch (error) {
    console.error('❌ Seeding error:', error);
    process.exit(1);
  }
};

seedDatabase();
