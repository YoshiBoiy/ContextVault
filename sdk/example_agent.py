from contextvault_sdk import ContextVaultClient
import asyncio

async def main():
    # 1. Initialize the client
    vault = ContextVaultClient()

    # 2. Define how the agent reacts to a context update
    @vault.on_update
    async def handle_update(item):
        print("\n" + "="*50)
        print(f"CONTEXT UPDATE RECEIVED: {item.get('_id', 'Unknown')}")
        print(f"NEW CONTEXT: {item.get('content_text', 'No content')}")
        print("AGENT STATUS: UPDATING CONTEXT AWARENESS...")
        print("="*50 + "\n")

    # 3. Start the connection
    await vault.connect()

if __name__ == "__main__":
    asyncio.run(main())
