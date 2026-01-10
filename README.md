# NEUROVAULT :: Live Neural Context Bus 🧠⚡

**Winner of the MongoDB Atlas Hackathon (Proposed Phase)**

NeuroVault is a high-performance orchestration layer designed for **AI Agentic Swarms**. It transforms MongoDB Atlas from a static database into a **Live World State** where agents synchronize their collective intelligence in real-time.

![NeuroVault Dashboard](https://github.com/YoshiBoiy/ContextVault/raw/main/screenshot.png) *(Placeholder if not yet uploaded)*

---

## 🚀 The Core Problem: Static Memory is Dead Memory
Traditional RAG (Retrieval-Augmented Generation) is a "pull" library. Agents fetch data once, then they are blind. If the laws change, the market pivots, or a colleague updates a rule while an agent is mid-reasoning, the agent **hallucinates based on stale context.**

## 💡 The Solution: NeuroVault
NeuroVault is a **Live Nervous System**. It doesn't just store memory; it *streams* it.
- **Liveness**: Agents are *interrupted* by real-time updates via **Atlas Change Streams**.
- **Governance**: An autonomous **Jury Agent** prunes "Semantic Drift" like a digital immune system.
- **Economy**: A **Synapse Marketplace** where expert context is monetized and shared.

---

## 🛠️ Tech Stack (Built on MongoDB Atlas)
- **Database**: MongoDB Atlas (Vector Search, Change Streams, Triggers, Time Series).
- **Embeddings**: Voyage AI (via Atlas Vector Search).
- **Backend**: FastAPI (Python) :: The context relay.
- **Frontend**: Next.js + Three.js :: High-fidelity visualization.
- **LLM**: OpenAI GPT-4o :: Jury Agent reasoning.

---

## 🕹️ Demo Phases: How to Judge
NeuroVault is built for a high-impact "Wow" demo. Follow the [Live Walkthrough](./brain/4737c703-04e6-43a2-97d4-9e0d5d6ed78d/walkthrough.md) to perform these:

### 1. The "Magic Pivot"
Update a rule in the Atlas UI (e.g., change a compliance limit). **Watch the 3D Dashboard pulse red instantly** as the agents receive the update signal.

### 2. The "Immune System"
Use the **"Force Semantic Drift"** button on the dashboard. Watch the Jury Agent autonomously detect the drift, validate it, and turn the visual node **Amber (Flagged)**.

### 3. The "Synapse Market"
Switch to the **Marketplace** view. Use the **"Add Expert Pack"** button to inject new expert curated memory from Atlas live into your swarm.

---

## 📥 Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- MongoDB Atlas Cluster (M0+ with Change Streams Enabled)

### Quick Start
1. **Clone the Repo**:
   ```bash
   git clone https://github.com/YoshiBoiy/ContextVault.git
   cd neurovault
   ```
2. **Setup Backend**:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Setup Frontend**:
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```

---

**NeuroVault: Giving AI a collective, reactive pulse.** Built with ❤️ on MongoDB Atlas.
