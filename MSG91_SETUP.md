# MSG91 Configuration Guide

## ✅ Current Setup

I've configured your MSG91 AuthKey in the backend `.env` file (not committed to git):

```
MSG91_AUTHKEY=your-authkey-here
```

**Note**: The actual AuthKey is stored in `backend/.env` file which is gitignored. Never commit this file.

## 📋 Next Steps

### 1. Get Widget ID from MSG91 Dashboard

You need to get your **Widget ID** from MSG91 dashboard:

1. Login to https://control.msg91.com/
2. Go to **Verify** → **OTP Widget**
3. Create a new widget or select existing one
4. Copy the **Widget ID** (format: `36616c764c79353732353431`)

### 2. Update Backend .env File

Add the Widget ID to `backend/.env`:

```bash
MSG91_WIDGET_ID=your-widget-id-here
```

### 3. Update Frontend .env File

Create `frontend/.env` file:

```bash
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_MSG91_WIDGET_ID=your-widget-id-here
```

### 4. DLT Template Setup (Important for India)

For SMS to work in India, you need to register a DLT template:

1. Go to MSG91 Dashboard → **DLT** → **Template Registration**
2. Create a template for OTP verification
3. Wait for approval (usually 24-48 hours)
4. Link the template to your widget

Template example:
```
Your OTP for TrustFlow is {{otp}}. Valid for 5 minutes. Do not share this OTP.
```

### 5. Test Configuration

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

3. Test OTP:
   - Go to http://localhost:5173/login
   - Widget should load (if Widget ID is configured)
   - Enter phone number
   - Receive OTP via SMS
   - Enter OTP and verify

## 🔑 Credentials Summary

**Backend** (`backend/.env`):
- ✅ `MSG91_AUTHKEY=your-authkey-here` (Configured locally, NOT in git)
- ⏳ `MSG91_WIDGET_ID=` (Need to add)
- ✅ `MSG91_SENDER_ID=TRUSTF` (Default)
- ✅ `OTP_PROVIDER=msg91` (Default)

**Frontend** (`frontend/.env`):
- ⏳ `VITE_MSG91_WIDGET_ID=` (Need to add)

## 📝 Important Notes

1. **Security**: `.env` files are in `.gitignore` - never commit these files
2. **Widget ID**: Different from AuthKey - you need both
3. **DLT Registration**: Required for SMS in India - can take 24-48 hours
4. **Testing**: Use test mode first before going live

## 🔗 Useful Links

- MSG91 Dashboard: https://control.msg91.com/
- MSG91 Docs: https://docs.msg91.com/
- OTP Widget Docs: https://docs.msg91.com/docs/otp-verification-widget

## 🐛 Troubleshooting

**Widget not loading?**
- Check Widget ID in frontend `.env`
- Check browser console for errors
- Verify widget is active in MSG91 dashboard

**OTP verification fails?**
- Check AuthKey in backend `.env`
- Verify API key is active in MSG91 dashboard
- Check backend logs for error messages

**SMS not received?**
- Check DLT template is approved
- Verify phone number format (should start with +91 for India)
- Check MSG91 balance/credits
