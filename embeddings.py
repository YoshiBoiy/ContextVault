"""
Embedding generation utilities using Voyage AI
"""
import os
from typing import List, Union
from voyageai import Client
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Voyage AI client
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
if not VOYAGE_API_KEY:
    raise ValueError("VOYAGE_API_KEY not found in environment variables. Please set it in .env file.")

client = Client(api_key=VOYAGE_API_KEY)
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
    result = client.embed(texts, model=EMBEDDING_MODEL)
    
    # Extract embeddings from result
    embeddings = result.embeddings
    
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

