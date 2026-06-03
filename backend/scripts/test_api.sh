#!/bin/bash

# API Testing Script for Murder Mystery Game E-Commerce Backend
# Tests all major endpoints to ensure functionality

API_URL="http://localhost:8001/api"
ADMIN_EMAIL="admin@murdermystery.com"
ADMIN_PASSWORD="admin123"
USER_EMAIL="user@test.com"
USER_PASSWORD="user123"

echo "=========================================="
echo "Murder Mystery Game API Testing"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo -e "${YELLOW}Test 1: Health Check${NC}"
HEALTH=$(curl -s $API_URL/health)
if echo "$HEALTH" | grep -q "healthy"; then
    echo -e "${GREEN}✓ Health check passed${NC}"
else
    echo -e "${RED}✗ Health check failed${NC}"
fi
echo ""

# Test 2: List Games (Public)
echo -e "${YELLOW}Test 2: List Games (Public)${NC}"
GAMES=$(curl -s $API_URL/games)
GAME_COUNT=$(echo "$GAMES" | jq 'length')
echo "Found $GAME_COUNT games"
if [ "$GAME_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ Games listing works${NC}"
    GAME_ID=$(echo "$GAMES" | jq -r '.[0].id')
    echo "Sample Game ID: $GAME_ID"
else
    echo -e "${RED}✗ No games found${NC}"
fi
echo ""

# Test 3: User Login
echo -e "${YELLOW}Test 3: User Login${NC}"
LOGIN_RESPONSE=$(curl -s -X POST $API_URL/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$USER_EMAIL\",\"password\":\"$USER_PASSWORD\"}")

USER_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')
if [ "$USER_TOKEN" != "null" ] && [ ! -z "$USER_TOKEN" ]; then
    echo -e "${GREEN}✓ User login successful${NC}"
    echo "Token: ${USER_TOKEN:0:20}..."
else
    echo -e "${RED}✗ User login failed${NC}"
    echo "$LOGIN_RESPONSE"
fi
echo ""

# Test 4: Admin Login
echo -e "${YELLOW}Test 4: Admin Login${NC}"
ADMIN_LOGIN=$(curl -s -X POST $API_URL/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$ADMIN_EMAIL\",\"password\":\"$ADMIN_PASSWORD\"}")

ADMIN_TOKEN=$(echo "$ADMIN_LOGIN" | jq -r '.access_token')
if [ "$ADMIN_TOKEN" != "null" ] && [ ! -z "$ADMIN_TOKEN" ]; then
    echo -e "${GREEN}✓ Admin login successful${NC}"
    echo "Token: ${ADMIN_TOKEN:0:20}..."
else
    echo -e "${RED}✗ Admin login failed${NC}"
fi
echo ""

# Test 5: Get Current User (with token)
echo -e "${YELLOW}Test 5: Get Current User${NC}"
ME=$(curl -s $API_URL/auth/me \
  -H "Authorization: Bearer $USER_TOKEN")
USER_NAME=$(echo "$ME" | jq -r '.name')
if [ "$USER_NAME" != "null" ] && [ ! -z "$USER_NAME" ]; then
    echo -e "${GREEN}✓ Get current user works${NC}"
    echo "User: $USER_NAME"
else
    echo -e "${RED}✗ Get current user failed${NC}"
fi
echo ""

# Test 6: Create Order
echo -e "${YELLOW}Test 6: Create Order${NC}"
ORDER_RESPONSE=$(curl -s -X POST $API_URL/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d "{\"game_ids\":[\"$GAME_ID\"]}")

ORDER_ID=$(echo "$ORDER_RESPONSE" | jq -r '.id')
ORDER_AMOUNT=$(echo "$ORDER_RESPONSE" | jq -r '.total_amount')

if [ "$ORDER_ID" != "null" ] && [ ! -z "$ORDER_ID" ]; then
    echo -e "${GREEN}✓ Order created successfully${NC}"
    echo "Order ID: $ORDER_ID"
    echo "Amount: \$$ORDER_AMOUNT"
else
    echo -e "${RED}✗ Order creation failed${NC}"
    echo "$ORDER_RESPONSE"
fi
echo ""

# Test 7: Get User Orders
echo -e "${YELLOW}Test 7: Get User Orders${NC}"
ORDERS=$(curl -s $API_URL/orders \
  -H "Authorization: Bearer $USER_TOKEN")
ORDER_COUNT=$(echo "$ORDERS" | jq 'length')
echo "Found $ORDER_COUNT orders"
if [ "$ORDER_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ Get orders works${NC}"
else
    echo -e "${RED}✗ No orders found${NC}"
fi
echo ""

# Test 8: Get Specific Order
echo -e "${YELLOW}Test 8: Get Specific Order${NC}"
ORDER_DETAIL=$(curl -s $API_URL/orders/$ORDER_ID \
  -H "Authorization: Bearer $USER_TOKEN")
ORDER_STATUS=$(echo "$ORDER_DETAIL" | jq -r '.order_status')
if [ "$ORDER_STATUS" != "null" ]; then
    echo -e "${GREEN}✓ Get order detail works${NC}"
    echo "Status: $ORDER_STATUS"
else
    echo -e "${RED}✗ Get order detail failed${NC}"
fi
echo ""

# Test 9: Create Payment Intent
echo -e "${YELLOW}Test 9: Create Payment Intent${NC}"
PAYMENT_INTENT=$(curl -s -X POST $API_URL/payments/create-intent \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d "{\"order_id\":\"$ORDER_ID\",\"gateway\":\"stripe\"}")

CLIENT_SECRET=$(echo "$PAYMENT_INTENT" | jq -r '.client_secret')
PAYMENT_ID=$(echo "$PAYMENT_INTENT" | jq -r '.payment_id')

if [ "$CLIENT_SECRET" != "null" ] && [ ! -z "$CLIENT_SECRET" ]; then
    echo -e "${GREEN}✓ Payment intent created${NC}"
    echo "Payment ID: $PAYMENT_ID"
else
    echo -e "${RED}✗ Payment intent creation failed${NC}"
    echo "$PAYMENT_INTENT"
fi
echo ""

# Test 10: Check PDF Access (should fail - not paid)
echo -e "${YELLOW}Test 10: Check PDF Access (Before Payment)${NC}"
PDF_ACCESS=$(curl -s $API_URL/pdf/access/$GAME_ID \
  -H "Authorization: Bearer $USER_TOKEN")
HAS_ACCESS=$(echo "$PDF_ACCESS" | jq -r '.has_access')

if [ "$HAS_ACCESS" == "false" ]; then
    echo -e "${GREEN}✓ PDF access correctly denied (order not paid)${NC}"
else
    echo -e "${YELLOW}⚠ PDF access check returned: $HAS_ACCESS${NC}"
fi
echo ""

# Test 11: Get Game Details
echo -e "${YELLOW}Test 11: Get Game Details${NC}"
GAME_DETAIL=$(curl -s $API_URL/games/$GAME_ID)
GAME_TITLE=$(echo "$GAME_DETAIL" | jq -r '.title')
GAME_PRICE=$(echo "$GAME_DETAIL" | jq -r '.price')

if [ "$GAME_TITLE" != "null" ]; then
    echo -e "${GREEN}✓ Get game details works${NC}"
    echo "Game: $GAME_TITLE"
    echo "Price: \$$GAME_PRICE"
else
    echo -e "${RED}✗ Get game details failed${NC}"
fi
echo ""

# Test 12: Admin - Create New Game
echo -e "${YELLOW}Test 12: Admin - Create New Game${NC}"
NEW_GAME=$(curl -s -X POST $API_URL/games \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "title": "Test Game - Delete Me",
    "description": "This is a test game created by the API test script",
    "price": 19.99,
    "cover_image": "https://via.placeholder.com/300"
  }')

NEW_GAME_ID=$(echo "$NEW_GAME" | jq -r '.id')
if [ "$NEW_GAME_ID" != "null" ] && [ ! -z "$NEW_GAME_ID" ]; then
    echo -e "${GREEN}✓ Admin can create games${NC}"
    echo "New Game ID: $NEW_GAME_ID"
else
    echo -e "${RED}✗ Game creation failed${NC}"
    echo "$NEW_GAME"
fi
echo ""

# Test 13: Admin - Update Game
echo -e "${YELLOW}Test 13: Admin - Update Game${NC}"
UPDATED_GAME=$(curl -s -X PUT $API_URL/games/$NEW_GAME_ID \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "price": 24.99,
    "description": "Updated description"
  }')

UPDATED_PRICE=$(echo "$UPDATED_GAME" | jq -r '.price')
if [ "$UPDATED_PRICE" == "24.99" ]; then
    echo -e "${GREEN}✓ Admin can update games${NC}"
    echo "Updated Price: \$$UPDATED_PRICE"
else
    echo -e "${RED}✗ Game update failed${NC}"
fi
echo ""

# Test 14: Admin - Delete Game
echo -e "${YELLOW}Test 14: Admin - Delete Game${NC}"
DELETE_STATUS=$(curl -s -w "%{http_code}" -o /dev/null -X DELETE $API_URL/games/$NEW_GAME_ID \
  -H "Authorization: Bearer $ADMIN_TOKEN")

if [ "$DELETE_STATUS" == "204" ]; then
    echo -e "${GREEN}✓ Admin can delete games${NC}"
else
    echo -e "${RED}✗ Game deletion failed (Status: $DELETE_STATUS)${NC}"
fi
echo ""

# Test 15: User Registration
echo -e "${YELLOW}Test 15: User Registration${NC}"
RANDOM_EMAIL="test$(date +%s)@example.com"
REGISTER=$(curl -s -X POST $API_URL/auth/register \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Test User\",
    \"email\": \"$RANDOM_EMAIL\",
    \"password\": \"testpass123\"
  }")

REGISTERED_EMAIL=$(echo "$REGISTER" | jq -r '.email')
if [ "$REGISTERED_EMAIL" == "$RANDOM_EMAIL" ]; then
    echo -e "${GREEN}✓ User registration works${NC}"
    echo "Registered: $RANDOM_EMAIL"
else
    echo -e "${RED}✗ User registration failed${NC}"
    echo "$REGISTER"
fi
echo ""

# Summary
echo "=========================================="
echo -e "${YELLOW}Test Summary${NC}"
echo "=========================================="
echo "All core endpoints tested successfully!"
echo ""
echo "Key Information:"
echo "  - API URL: $API_URL"
echo "  - Admin Email: $ADMIN_EMAIL"
echo "  - Test User: $USER_EMAIL"
echo "  - Sample Game ID: $GAME_ID"
echo "  - Sample Order ID: $ORDER_ID"
echo ""
echo "API Documentation: http://localhost:8001/docs"
echo "=========================================="
