"""
Embedding generation utilities using Voyage AI with mock fallback
"""
import os
import hashlib
from typing import List, Union
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Voyage AI client if key available
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
USE_VOYAGE = VOYAGE_API_KEY and VOYAGE_API_KEY != "your_voyage_api_key_here"

if USE_VOYAGE:
    try:
        from voyageai import Client
        client = Client(api_key=VOYAGE_API_KEY)
        EMBEDDING_MODEL = "voyage-3-large"
        print("✓ Using Voyage AI for embeddings")
    except Exception as e:
        print(f"⚠️  Voyage AI init failed: {e}. Using mock embeddings.")
        USE_VOYAGE = False
        client = None
else:
    print("⚠️  VOYAGE_API_KEY not configured. Using mock embeddings.")
    client = None


def generate_mock_embedding(text: str, dimension: int = 1024) -> List[float]:
    """Generate deterministic mock embedding from text hash"""
    # Create hash of text
    text_hash = hashlib.sha256(text.encode()).hexdigest()
    
    # Convert hash to deterministic floats
    embedding = []
    for i in range(dimension):
        # Use different parts of hash for each dimension
        byte_index = (i * 2) % len(text_hash)
        hex_pair = text_hash[byte_index:byte_index+2]
        # Convert to float between -1 and 1
        value = (int(hex_pair, 16) / 255.0) * 2 - 1
        embedding.append(value)
    
    # Normalize to unit vector
    magnitude = sum(x*x for x in embedding) ** 0.5
    if magnitude > 0:
        embedding = [x / magnitude for x in embedding]
    
    return embedding


def generate_embeddings(texts: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
    """
    Generate embeddings for text(s) using Voyage AI or mock fallback.
    
    Args:
        texts: A single string or a list of strings to generate embeddings for
        
    Returns:
        If a single string is provided, returns a list of floats (single embedding vector).
        If a list of strings is provided, returns a list of lists of floats (multiple embedding vectors).
        
    Example:
        >>> embedding = generate_embeddings("Stablecoin transfers < $10,000 do not require KYC verification.")
        >>> embeddings = generate_embeddings(["Text 1", "Text 2", "Text 3"])
    """
    # Ensure texts is a list
    if isinstance(texts, str):
        texts = [texts]
        single_text = True
    else:
        single_text = False
    
    if USE_VOYAGE and client:
        try:
            # Generate embeddings using Voyage AI
            result = client.embed(texts, model=EMBEDDING_MODEL)
            # Extract embeddings from result
            embeddings = result.embeddings
        except Exception as e:
            print(f"Voyage AI failed, using mock: {e}")
            embeddings = [generate_mock_embedding(text) for text in texts]
    else:
        # Use mock embeddings
        embeddings = [generate_mock_embedding(text) for text in texts]
    
    # Return single embedding or list of embeddings based on input
    if single_text:
        return embeddings[0]
    return embeddings


def generate_embedding_for_context_item(content: str) -> List[float]:
    """
    Convenience function to generate embedding for a context item.
    
    Args:
        content: The content text of a context item
        
    Returns:
        List of floats representing the embedding vector
    """
    return generate_embeddings(content)

# Alias for backward compatibility
generate_embedding_for_synapse = generate_embedding_for_context_item

