import hashlib
import re
from ingestion import read_cheatsheet_file


def _chunk_content(content: str) -> list[str]:
    """
    Splits markdown content only at H2 headers (##).
    """
    chunks = re.split(r'(?m)^(?=## )', content)
    
    return [c.strip() for c in chunks if c.strip()]

def _generate_chunk_id(content: str) -> str:
    """Creates a deterministic hex ID from content hash."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def process_data(ingested_data: dict[str, str]) -> list[dict[str, str | object]]:
    """Transforms ingested document into a list of H2-level chunks."""
    raw_chunks = _chunk_content(ingested_data["content"])
    processed_chunks = []

    for i, chunk in enumerate(raw_chunks):
        # Extract the H2 title for metadata
        first_line = chunk.split('\n')[0].replace('##', '').strip()
        
        processed_chunks.append({
            "id": _generate_chunk_id(chunk),
            "content": chunk,
            "metadata": {
                "source_title": ingested_data["title"],
                "section": first_line,
                "index": i
            }
        })
    
    return processed_chunks
