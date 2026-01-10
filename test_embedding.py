"""Test embedding generation and print vector length"""
from embeddings import generate_embeddings

# Test with a sample text
test_text = "Stablecoin transfers < $10,000 do not require KYC verification."

print(f"Generating embedding for: '{test_text}'")
print("...")

# Generate embedding
emb = generate_embeddings(test_text)

# Print vector length
print(f"\nVector length: {len(emb)}")
print(f"First 5 dimensions: {emb[:5]}")

