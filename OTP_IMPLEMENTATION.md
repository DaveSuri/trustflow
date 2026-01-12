# MSG91 OTP Authentication Implementation

## ✅ Implementation Complete

I've implemented MSG91 OTP-based authentication for TrustFlow. Here's what was done:

### Backend Changes

1. **OTP Service Integration** (`backend/app/integrations/otp.py`)
   - MSG91 token verification service
   - Verifies JWT tokens from MSG91 widget
   - Returns phone/email from verified token

2. **Authentication API Updates** (`backend/app/api/auth.py`)
   - `POST /api/v1/auth/login` - Now accepts OTP token instead of password
   - `POST /api/v1/auth/register` - Now accepts OTP token, auto-creates account if user exists
   - Removed password-based authentication

3. **User Model Updates** (`backend/app/models/user.py`)
   - `hashed_password` is now nullable (optional for OTP auth)
   - `email` and `phone` are now nullable (one required)

4. **Configuration** (`backend/app/core/config.py`)
   - Added MSG91 configuration:
     - `MSG91_AUTHKEY`
     - `MSG91_WIDGET_ID`
     - `MSG91_SENDER_ID`
     - `OTP_PROVIDER`

### Frontend Changes

1. **OTP Widget Component** (`frontend/src/components/OTPWidget.tsx`)
   - React component for MSG91 OTP widget
   - Loads MSG91 script dynamically
   - Handles success/failure callbacks

2. **Login Page** (`frontend/src/pages/Login.tsx`)
   - Updated to use OTP widget instead of password
   - Optional identifier field (phone/email)
   - Integrates with MSG91 widget

3. **Register Page** (`frontend/src/pages/Register.tsx`)
   - Updated to use OTP widget
   - Optional identifier field
   - Auto-registers or logs in existing users

4. **Auth Service** (`frontend/src/services/auth.ts`)
   - Updated to use OTP token instead of password
   - `login(otpToken)` instead of `login(email, password)`
   - `register(otpToken, ...)` instead of password-based

## 🔧 Setup Instructions

### 1. MSG91 Sign-up & Configuration

1. Sign up at https://msg91.com/signup
2. Get your AuthKey from dashboard
3. Create an OTP widget and get Widget ID
4. Set up DLT template (MSG91 will guide you)

### 2. Environment Variables

**Backend** (`backend/.env`):
```bash
MSG91_AUTHKEY=your-authkey-here
MSG91_WIDGET_ID=your-widget-id-here
MSG91_SENDER_ID=TRUSTF
OTP_PROVIDER=msg91
```

**Frontend** (`frontend/.env`):
```bash
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_MSG91_WIDGET_ID=your-widget-id-here
```

### 3. How It Works

1. **User Flow**:
   - User visits login/register page
   - MSG91 widget loads and shows OTP input
   - User enters phone/email (optional - widget can detect from UPI app)
   - User receives OTP via SMS/Email
   - User enters OTP in widget
   - Widget validates OTP and returns JWT token
   - Frontend sends token to backend `/auth/login` or `/auth/register`
   - Backend verifies token with MSG91 API
   - Backend returns TrustFlow JWT token
   - User is authenticated

2. **Backend Flow**:
   - Receives OTP token from frontend
   - Calls MSG91 API: `POST https://control.msg91.com/api/v5/widget/verifyAccessToken`
   - MSG91 returns phone/email if valid
   - Backend finds/creates user by phone/email
   - Backend generates TrustFlow JWT token
   - Returns token to frontend

### 4. MSG91 API Endpoint

The backend uses MSG91's verification endpoint:
```
POST https://control.msg91.com/api/v5/widget/verifyAccessToken
Content-Type: application/json

{
  "authkey": "{Your MSG91 AuthKey}",
  "access-token": "{jwt_token_from_otp_widget}"
}
```

Response (Success):
```json
{
  "type": "success",
  "phone": "+91XXXXXXXXXX",
  "email": "user@example.com"
}
```

### 5. Testing

1. Start backend:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. Start frontend:
   ```bash
   cd frontend
   npm run dev
   ```

3. Test flow:
   - Go to http://localhost:5173/login
   - Enter phone number (or leave empty to use UPI app number)
   - Click "Send OTP" in widget
   - Enter OTP received
   - Should authenticate and redirect to /deals

## 📝 Notes

- **Password-less**: No passwords stored or required
- **Auto-register**: If user doesn't exist on login, they're automatically registered
- **Phone/Email**: User can use either phone or email (at least one required)
- **DLT Compliance**: MSG91 handles DLT registration, but you need to set up template
- **Widget ID**: Get this from MSG91 dashboard after creating widget
- **AuthKey**: Your MSG91 API key from dashboard

## 🔒 Security Notes

- OTP tokens are short-lived (MSG91 manages expiry)
- Backend always verifies token with MSG91 (no local validation)
- TrustFlow JWT tokens are separate from MSG91 tokens
- Phone/email are verified by MSG91 before user creation

## 🐛 Troubleshooting

1. **Widget not loading**: Check Widget ID in frontend .env
2. **OTP verification fails**: Check AuthKey in backend .env
3. **DLT errors**: Set up DLT template in MSG91 dashboard
4. **Phone not detected**: User needs to enter phone/email manually
