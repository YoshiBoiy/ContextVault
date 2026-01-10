from neurovault_sdk import NeuroVaultClient
import asyncio

async def main():
    # 1. Initialize the client
    vault = NeuroVaultClient()

    # 2. Define how the agent reacts to a context update (impulse)
    @vault.on_impulse
    async def handle_update(synapse):
        print("\n" + "="*50)
        print(f"NEURAL IMPULSE RECEIVED: {synapse['name']}")
        print(f"NEW CONTEXT: {synapse['content']}")
        print("AGENT STATUS: PIVOTING REASONING STRATEGY...")
        print("="*50 + "\n")

    # 3. Start the connection
    await vault.connect()

if __name__ == "__main__":
    asyncio.run(main())
