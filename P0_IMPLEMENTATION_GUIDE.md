# P0 Implementation Guide - Service Sign-ups & Setup

## 🔴 P0 Items to Implement

### 1. OTP-based Authentication (TF-2.1)

**What's needed**: SMS OTP service for Indian phone numbers

**Recommended Service Providers**:

#### Option A: Twilio (International, Easy Setup)
- **URL**: https://www.twilio.com/
- **India Support**: ✅ Yes (via Twilio India)
- **Pricing**: ~₹0.50-1.00 per SMS
- **Sign-up**: https://www.twilio.com/try-twilio
- **Pros**: Easy integration, good documentation, reliable
- **Cons**: Slightly more expensive
- **Free Tier**: $15.50 credit to start

#### Option B: MSG91 (Indian, Best for India)
- **URL**: https://msg91.com/
- **India Support**: ✅ Native Indian service
- **Pricing**: ~₹0.20-0.50 per SMS
- **Sign-up**: https://msg91.com/signup
- **Pros**: Cheapest, Indian compliance, DLT registered
- **Cons**: Documentation can be better
- **Free Tier**: 100 SMS/month

#### Option C: TextLocal (Indian, Popular)
- **URL**: https://www.textlocal.in/
- **India Support**: ✅ Native Indian service
- **Pricing**: ~₹0.30-0.60 per SMS
- **Sign-up**: https://www.textlocal.in/signup/
- **Pros**: Good for Indian market, easy setup
- **Cons**: UI can be cluttered
- **Free Tier**: 100 SMS (one-time)

#### Option D: Fast2SMS (Indian, Very Cheap)
- **URL**: https://www.fast2sms.com/
- **India Support**: ✅ Native Indian service
- **Pricing**: ~₹0.10-0.30 per SMS (cheapest)
- **Sign-up**: https://www.fast2sms.com/sign-up
- **Pros**: Very affordable, good for high volume
- **Cons**: Less polished API
- **Free Tier**: 10 SMS/day

**Recommendation**: Start with **MSG91** or **TextLocal** for MVP (Indian compliance, good pricing), switch to Fast2SMS if scaling.

**DLT Registration**: Required for Indian SMS. All providers handle this, but MSG91/TextLocal have better support.

---

### 2. Background Scheduler for Auto-approval (TF-3.7)

**What's needed**: Background job system (no signup needed, but infrastructure choice)

**Options**:

#### Option A: Celery + Redis (Recommended)
- **No signup needed** - Self-hosted
- **Redis**: Already in docker-compose.yml ✅
- **Pros**: Production-ready, scalable, widely used
- **Cons**: More complex setup
- **Action**: Just implement the code (already have Celery in requirements.txt)

#### Option B: APScheduler (Simpler, MVP)
- **No signup needed** - In-process scheduler
- **Pros**: Simpler, good for MVP
- **Cons**: Single server only
- **Action**: Add to requirements.txt and implement

#### Option C: AWS EventBridge / GCP Cloud Scheduler (Cloud)
- **Signup**: AWS (https://aws.amazon.com/) or GCP (https://cloud.google.com/)
- **Pros**: Managed service, serverless
- **Cons**: Vendor lock-in, costs
- **Recommendation**: Use Celery for now, migrate later if needed

**Recommendation**: Use **Celery + Redis** (already have infrastructure). No signup needed.

---

### 3. Real Bank Sandbox Integration (TF-4.1, 4.5, 4.6)

**What's needed**: UPI + Escrow APIs (Payment Gateway / Bank)

**Recommended Providers** (India-specific):

#### Option A: Razorpay (Recommended for MVP)
- **URL**: https://razorpay.com/
- **Services**: UPI, Escrow (via Marketplace), Collect API
- **Sign-up**: https://razorpay.com/business-signup/
- **Sandbox**: ✅ Yes (test mode)
- **Escrow**: ✅ Marketplace escrow (fits use case)
- **Pricing**: 2% per transaction
- **Pros**: Easy integration, great docs, popular, escrow support
- **Cons**: Escrow is via Marketplace product
- **Free Tier**: Test mode available

#### Option B: Cashfree Payments
- **URL**: https://www.cashfree.com/
- **Services**: UPI, Escrow (via Payouts)
- **Sign-up**: https://www.cashfree.com/signup
- **Sandbox**: ✅ Yes
- **Escrow**: ⚠️ Via Payouts API (manual escrow management)
- **Pricing**: 1.75-2% per transaction
- **Pros**: Good for Indian market, reasonable pricing
- **Cons**: Escrow needs manual management
- **Free Tier**: Test mode available

#### Option C: PayU (Indian, Large Scale)
- **URL**: https://payu.in/
- **Services**: UPI, Escrow (enterprise)
- **Sign-up**: https://www.payu.in/business-signup
- **Sandbox**: ✅ Yes
- **Escrow**: ⚠️ Enterprise feature
- **Pricing**: 2-2.5% per transaction
- **Pros**: Enterprise-grade, good support
- **Cons**: Complex setup, escrow requires enterprise
- **Free Tier**: Test mode available

#### Option D: Direct Bank Integration (HDFC, ICICI, Axis)
- **Banks**: HDFC Bank, ICICI Bank, Axis Bank
- **Services**: Direct UPI + Escrow APIs
- **Sign-up**: Contact bank's API banking team
- **Sandbox**: ⚠️ Varies by bank
- **Escrow**: ✅ Native escrow support
- **Pros**: Direct integration, better rates
- **Cons**: Complex setup, longer approval time, enterprise only
- **Recommendation**: Use Razorpay for MVP, migrate to direct bank later

#### Option E: Juspay (UPI Focus)
- **URL**: https://www.juspay.in/
- **Services**: UPI, Payment Links
- **Sign-up**: https://www.juspay.in/signup
- **Sandbox**: ✅ Yes
- **Escrow**: ❌ No native escrow
- **Pricing**: ~1.5% per transaction
- **Pros**: UPI-focused, good rates
- **Cons**: No escrow support
- **Recommendation**: Not ideal for escrow use case

**Recommendation**: Start with **Razorpay Marketplace** (sandbox mode):
1. Sign up at https://razorpay.com/business-signup/
2. Enable Marketplace product
3. Use UPI Collect API for payments
4. Use Escrow API for holding/releasing funds
5. Use Test mode for development

**Alternative**: If Razorpay Marketplace doesn't fit, use **Cashfree** with manual escrow management.

**Important Notes**:
- All providers require **business registration** (Company/LLP/Partnership)
- **GST registration** may be required for production
- **Bank account verification** required
- **KYC documents** required (PAN, Business proof)

---

### 4. Minimal Unit + Integration Tests (TF-10.1, 10.2)

**What's needed**: Testing framework (no signup needed)

**Options**:

#### Option A: pytest (Python Testing - Recommended)
- **No signup needed** - Open source
- **Already standard** for Python/FastAPI
- **Action**: Add to requirements.txt and write tests
- **Coverage**: Use pytest-cov for coverage reports

#### Option B: GitHub Actions (CI/CD - Free)
- **Signup**: GitHub account (you have this)
- **URL**: https://github.com/features/actions
- **Free Tier**: ✅ Free for public repos, 2000 min/month for private
- **Action**: Create `.github/workflows/test.yml`
- **Use Case**: Run tests on every push/PR

#### Option C: CircleCI / Travis CI (CI/CD - Optional)
- **CircleCI**: https://circleci.com/ (free tier: 400 credits/month)
- **Travis CI**: https://travis-ci.org/ (free for open source)
- **Recommendation**: Use GitHub Actions (free, integrated)

#### Option D: Test Coverage Services (Optional)
- **Codecov**: https://codecov.io/ (free for open source)
- **Coveralls**: https://coveralls.io/ (free for open source)
- **Recommendation**: Add later, not critical for MVP

**Recommendation**: 
1. Use **pytest** for testing (add to requirements.txt)
2. Use **GitHub Actions** for CI/CD (free, no additional signup)
3. Add coverage reporting later (optional)

**No signup needed** for basic testing - just implement the code.

---

## 📋 Sign-up Checklist

### Immediate Sign-ups Needed:

1. **✅ Razorpay** (Bank/PG)
   - URL: https://razorpay.com/business-signup/
   - Time: 1-2 hours (verification can take 1-2 days)
   - Needed for: Payment APIs, Escrow

2. **✅ MSG91 or TextLocal** (OTP/SMS)
   - URL: https://msg91.com/signup OR https://www.textlocal.in/signup/
   - Time: 30 minutes (instant activation)
   - Needed for: OTP authentication

### Optional Sign-ups (Can Do Later):

3. **GitHub Actions** (Already have GitHub account ✅)
   - No additional signup needed
   - Just create workflow files

4. **AWS/GCP** (If using cloud scheduler - Optional)
   - Only if not using Celery
   - Recommendation: Use Celery for MVP

---

## 🚀 Implementation Order

### Phase 1: Set up Services (Day 1)
1. Sign up for Razorpay (get sandbox API keys)
2. Sign up for MSG91/TextLocal (get API keys)
3. Add credentials to `.env.example`

### Phase 2: Implement Features (Day 2-3)
1. OTP authentication (using MSG91/TextLocal)
2. Background scheduler (Celery + Redis)
3. Bank integration (Razorpay sandbox)
4. Basic tests (pytest)

### Phase 3: CI/CD (Day 4)
1. Set up GitHub Actions workflow
2. Run tests on push

---

## 📝 Environment Variables to Add

```bash
# OTP Service
OTP_PROVIDER=msg91  # or textlocal, twilio, fast2sms
MSG91_API_KEY=your_api_key
MSG91_SENDER_ID=TRUSTF

# Razorpay
RAZORPAY_KEY_ID=rzp_test_xxx
RAZORPAY_KEY_SECRET=xxx
RAZORPAY_MODE=sandbox  # or live

# Celery (if using)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

---

## 🔗 Quick Links

- **Razorpay Sign-up**: https://razorpay.com/business-signup/
- **Razorpay Docs**: https://razorpay.com/docs/
- **MSG91 Sign-up**: https://msg91.com/signup
- **MSG91 Docs**: https://docs.msg91.com/
- **TextLocal Sign-up**: https://www.textlocal.in/signup/
- **TextLocal Docs**: https://www.textlocal.in/send-sms/api/

---

## ⚠️ Important Notes

1. **Business Registration**: Bank/PG signups require business documents (Company/LLP/Partnership)
2. **DLT Registration**: For SMS in India, providers handle this but you need to register template
3. **Sandbox First**: Always start with sandbox/test mode
4. **Rate Limits**: Be aware of API rate limits for OTP services
5. **Compliance**: Ensure GDPR/data privacy compliance for OTP storage
