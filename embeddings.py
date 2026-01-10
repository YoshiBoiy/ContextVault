"""
Embedding generation utilities using Voyage AI
"""
import os
from typing import List, Union
from voyageai import Client
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Client initialization is done lazily
client = None
EMBEDDING_MODEL = "voyage-3-large"

def get_client():
    global client
    if client is None:
        api_key = os.getenv("VOYAGE_API_KEY")
        if not api_key:
            print("⚠️ VOYAGE_API_KEY not found. Using mock embeddings.")
            return None
        try:
            client = Client(api_key=api_key)
        except Exception as e:
            print(f"⚠️ Failed to initialize Voyage Client: {e}")
            return None
    return client
EMBEDDING_MODEL = "voyage-3-large"


def generate_embeddings(texts: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
    """
    Generate embeddings for text(s) using Voyage AI voyage-3-large model.
    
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
    
    # Generate embeddings using Voyage AI
    try:
        voyage_client = get_client()
        if not voyage_client:
            raise ValueError("Voyage Client not initialized")
            
        result = voyage_client.embed(texts, model=EMBEDDING_MODEL)
        # Extract embeddings from result
        embeddings = result.embeddings
    except Exception as e:
        print(f"Voyage AI Embedding failed: {e}")
        # Return dummy vector (1024 dims for voyage-3-large)
        dummy_vector = [0.01] * 1024
        if single_text:
            return dummy_vector
        return [dummy_vector] * len(texts)
    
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

