#!/bin/bash
# Test all Tarot Místico API endpoints

BASE_URL="http://localhost:5555"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🔮 Testing Tarot Místico API Endpoints"
echo "========================================"
echo ""

# Test health endpoint
echo "1. Testing /api/health"
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/health")
STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Health check: $BODY"
else
    echo -e "${RED}✗ FAIL${NC} - Health check failed (HTTP $STATUS)"
fi
echo ""

# Test info endpoint
echo "2. Testing /api/info"
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/info")
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - API info retrieved"
else
    echo -e "${RED}✗ FAIL${NC} - API info failed (HTTP $STATUS)"
fi
echo ""

# Test user registration
echo "3. Testing POST /api/auth/register"
TIMESTAMP=$(date +%s)
TEST_EMAIL="test${TIMESTAMP}@example.com"
TEST_USER="testuser${TIMESTAMP}"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$TEST_EMAIL\",\"username\":\"$TEST_USER\",\"password\":\"password123\"}")
STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)
if [ "$STATUS" = "201" ]; then
    echo -e "${GREEN}✓ PASS${NC} - User registered: $TEST_USER"
    ACCESS_TOKEN=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
    echo "  Access token obtained"
else
    echo -e "${RED}✗ FAIL${NC} - Registration failed (HTTP $STATUS): $BODY"
    exit 1
fi
echo ""

# Test login
echo "4. Testing POST /api/auth/login"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$TEST_EMAIL\",\"password\":\"password123\"}")
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Login successful"
else
    echo -e "${RED}✗ FAIL${NC} - Login failed (HTTP $STATUS)"
fi
echo ""

# Test get profile (requires JWT)
echo "5. Testing GET /api/user/profile (authenticated)"
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/user/profile" \
  -H "Authorization: Bearer $ACCESS_TOKEN")
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Profile retrieved"
else
    echo -e "${RED}✗ FAIL${NC} - Profile failed (HTTP $STATUS)"
fi
echo ""

# Test update profile
echo "6. Testing PUT /api/user/profile"
RESPONSE=$(curl -s -w "\n%{http_code}" -X PUT "$BASE_URL/api/user/profile" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"username":"updated_user"}')
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Profile updated"
else
    echo -e "${YELLOW}⚠ WARN${NC} - Profile update (HTTP $STATUS)"
fi
echo ""

# Test theme update
echo "7. Testing PUT /api/user/theme"
RESPONSE=$(curl -s -w "\n%{http_code}" -X PUT "$BASE_URL/api/user/theme" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"theme":"light"}')
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Theme updated"
else
    echo -e "${YELLOW}⚠ WARN${NC} - Theme update (HTTP $STATUS)"
fi
echo ""

# Test subscription status
echo "8. Testing GET /api/subscription/status"
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/subscription/status" \
  -H "Authorization: Bearer $ACCESS_TOKEN")
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Subscription status retrieved"
else
    echo -e "${RED}✗ FAIL${NC} - Subscription status failed (HTTP $STATUS)"
fi
echo ""

# Test create reading
echo "9. Testing POST /api/readings/ (create reading)"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/readings/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "spread_type": "una_carta",
    "question": "What should I focus on today?",
    "cards": [{"nombre": "El Loco", "invertida": false}]
  }')
STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)
if [ "$STATUS" = "201" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Reading created"
    READING_ID=$(echo "$BODY" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
    echo "  Reading ID: $READING_ID"
else
    echo -e "${RED}✗ FAIL${NC} - Create reading failed (HTTP $STATUS): $BODY"
fi
echo ""

# Test get readings history
echo "10. Testing GET /api/readings/ (reading history)"
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/readings/" \
  -H "Authorization: Bearer $ACCESS_TOKEN")
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Reading history retrieved"
else
    echo -e "${RED}✗ FAIL${NC} - Reading history failed (HTTP $STATUS)"
fi
echo ""

# Test get specific reading
if [ ! -z "$READING_ID" ]; then
    echo "11. Testing GET /api/readings/$READING_ID (specific reading)"
    RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/readings/$READING_ID" \
      -H "Authorization: Bearer $ACCESS_TOKEN")
    STATUS=$(echo "$RESPONSE" | tail -n1)
    if [ "$STATUS" = "200" ]; then
        echo -e "${GREEN}✓ PASS${NC} - Specific reading retrieved"
    else
        echo -e "${RED}✗ FAIL${NC} - Get reading failed (HTTP $STATUS)"
    fi
    echo ""
    
    # Test toggle favorite
    echo "12. Testing PUT /api/readings/$READING_ID/favorite"
    RESPONSE=$(curl -s -w "\n%{http_code}" -X PUT "$BASE_URL/api/readings/$READING_ID/favorite" \
      -H "Authorization: Bearer $ACCESS_TOKEN")
    STATUS=$(echo "$RESPONSE" | tail -n1)
    if [ "$STATUS" = "200" ]; then
        echo -e "${GREEN}✓ PASS${NC} - Favorite toggled"
    else
        echo -e "${YELLOW}⚠ WARN${NC} - Toggle favorite (HTTP $STATUS)"
    fi
    echo ""
fi

# Test unauthorized access
echo "13. Testing unauthorized access (no JWT)"
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/user/profile")
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "401" ] || [ "$STATUS" = "422" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Unauthorized access correctly blocked"
else
    echo -e "${RED}✗ FAIL${NC} - Unauthorized access not blocked (HTTP $STATUS)"
fi
echo ""

# Test invalid login
echo "14. Testing invalid login credentials"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"invalid@test.com","password":"wrongpassword"}')
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "401" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Invalid credentials rejected"
else
    echo -e "${YELLOW}⚠ WARN${NC} - Invalid login (HTTP $STATUS)"
fi
echo ""

# Test premium-only spread (should fail for free user)
echo "15. Testing premium spread access (free user)"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/readings/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "spread_type": "cruz_celta",
    "question": "Premium test",
    "cards": []
  }')
STATUS=$(echo "$RESPONSE" | tail -n1)
if [ "$STATUS" = "403" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Premium spread correctly blocked for free user"
else
    echo -e "${YELLOW}⚠ WARN${NC} - Premium access control (HTTP $STATUS)"
fi
echo ""

echo "========================================"
echo "✅ Endpoint testing complete!"
echo ""
