# 🎯 HACKATHON DEMO GUIDE

## Quick Start (3 Minutes to Demo-Ready)

### 1. Start Backend
```bash
cd /Users/q899346/workspace/ContextVault-main/backend
../.venv/bin/python main.py
```

### 2. Start Frontend
```bash
cd /Users/q899346/workspace/ContextVault-main/frontend
npm run dev
```

### 3. Open Demo
Navigate to: **http://localhost:3000/hackathon**

---

## 🎬 Demo Script (2-3 Minutes)

### The Story
"I need to write about AI agents in fintech, but I need it to be board-safe and regulatory compliant."

### Step-by-Step Demo

**1. Generate Baseline Answer (20 seconds)**
- Show the question input
- Click "Generate Baseline Answer"
- **Point out:** Generic, unstructured answer without compliance guidance

**2. Search for Memory Packs (15 seconds)**
- Click "Search Memory Packs to Improve"
- **Show:** Multiple memory packs with prices
- **Highlight:** "Fintech Compliance & Board-Safe Communication Guide" ($0.03)

**3. Preview Memory Pack (10 seconds)**
- Click "Preview" on the compliance guide
- **Show:** Redacted preview text
- **Point out:** Can see preview but not full content (payment gate)

**4. Unlock Memory Pack (30 seconds)**
- Click "Unlock $0.03"
- **Show payment happens:** Grant ID appears
- **Show TTL countdown:** "Time Remaining: 1:30" or similar
- **Point out:** Improved answer automatically generated

**5. Compare Answers (45 seconds)**
- **Scroll to show both answers side by side:**
  - Baseline: Generic, no structure
  - Improved: Structured sections, compliance warnings, approved phrases, sources
- **Highlight improvements:**
  - Executive Summary
  - Key facts with regulatory citations
  - Compliance warnings (⚠️ rules)
  - Approved terminology
  - Source references

**6. Demonstrate TTL Expiry (30 seconds)**
- **Show countdown timer** decreasing
- Wait for timer to reach 0:00 (or close)
- **Show:** "Grant Expired" message appears
- **Point out:** MongoDB TTL index automatically expired the grant

**7. Verify Expiry (10 seconds)**
- Try to use the grant again (won't work)
- **Show:** Access denied message
- **Explain:** Must pay again to re-unlock

---

## 🎯 Key Demo Points to Emphasize

### 1. Payment Gating
✅ Preview shows redacted content (free)
✅ Full content requires payment
✅ Payment creates access grant with receipt

### 2. TTL Expiry (Critical!)
✅ Grant has countdown timer
✅ MongoDB TTL index automatically expires
✅ After expiry, access is revoked
✅ Demo shows real-time expiry

### 3. Answer Improvement
✅ Baseline is generic
✅ With memory pack: structured, compliant, sourced
✅ Visible quality difference

### 4. x402 Integration Ready
✅ Payment service has x402 stub
✅ Currently uses mock payments
✅ Easy to swap in real x402 calls
✅ Receipt structure matches x402 format

---

## 💡 Technical Highlights

### MongoDB Collections
- ✅ `memories` - Memory packs with embeddings
- ✅ `access_grants` - With TTL index for auto-expiry
- ✅ `payments` - Payment records
- ✅ `usage_events` - Usage logging

### API Endpoints
- ✅ `POST /api/demo/search` - Vector search memories
- ✅ `POST /api/demo/unlock` - Pay & create grant
- ✅ `GET /api/demo/memory` - Access with grant
- ✅ `POST /api/demo/generate` - Generate answers
- ✅ `GET /api/demo/grant-status` - Check TTL

### Features
- ✅ Vector embeddings (Voyage AI)
- ✅ TTL-based grants (MongoDB)
- ✅ Mock + real payment support
- ✅ Answer generation (mock or OpenAI)

---

## 🐛 Troubleshooting

### Backend won't start
```bash
cd /Users/q899346/workspace/ContextVault-main
.venv/bin/python backend/main.py
```

### Memory packs not showing
```bash
.venv/bin/python scripts/seed_memories.py
```

### Grant not expiring
- Default TTL is 2 minutes
- Check MongoDB TTL index exists on `access_grants` collection
- Field: `expires_at`, expire after: `0` seconds

### Frontend can't reach API
- Check backend is running on port 8000
- Verify `http://localhost:8000/docs` shows API docs
- Check CORS is enabled in backend

---

## 📊 Demo Success Criteria

- [ ] User can ask a question
- [ ] Baseline answer appears (generic)
- [ ] Search finds relevant memory packs
- [ ] Preview shows redacted content
- [ ] Unlock triggers payment flow
- [ ] Grant ID and expiry time displayed
- [ ] Improved answer uses memory content
- [ ] TTL countdown shows live
- [ ] Grant expires and access revoked
- [ ] Demo completes under 3 minutes

---

## 🎨 Demo Tips

### Visual Flow
1. **Question** → Baseline (yellow warning)
2. **Search** → Cards with prices (purple)
3. **Preview** → Modal with redacted text
4. **Unlock** → Green success + countdown
5. **Improved** → Green gradient with sources
6. **Expired** → Red alert

### What to Say
- "Without context, AI gives generic answers"
- "Memory packs contain domain expertise"
- "Payment unlocks full content temporarily"
- "TTL ensures time-based access control"
- "After expiry, must pay again"

### Common Questions
**Q: Why not permanent access?**
A: TTL demos temporary licensing, prevents unauthorized sharing

**Q: Is this real x402?**
A: Mock now, stub ready for real x402 integration

**Q: How fast is vector search?**
A: Sub-second with Atlas, fallback to text search if needed

---

## 🚀 Next Steps After Demo

1. Add real x402 payment integration
2. Connect to real LLM for better answers
3. Add more memory packs
4. Implement user accounts
5. Add billing dashboard
6. Production deployment

---

**Demo URL:** http://localhost:3000/hackathon
**API Docs:** http://localhost:8000/docs
**Backend Port:** 8000
**Frontend Port:** 3000

**🎉 You're ready to demo!**
