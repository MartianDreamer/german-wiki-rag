from processing import _chunk_content, _generate_chunk_id, process_data

def test_chunk_content_splitting():
    """Verify that we split only on H2 and keep H3 within the chunk."""
    content = (
        "## Section 1\n"
        "Some rules here.\n"
        "### Sub-rule 1\n"
        "Details.\n"
        "## Section 2\n"
        "More rules."
    )
    
    chunks = _chunk_content(content)
    
    # Assertions
    assert len(chunks) == 2
    assert "### Sub-rule 1" in chunks[0], "H3 should remain part of the H2 chunk"
    assert chunks[1].startswith("## Section 2")

def test_generate_chunk_id_consistency():
    """Ensure the ID is deterministic and follows SHA-256 length."""
    text = "ich bin ein Berliner"
    id1 = _generate_chunk_id(text)
    id2 = _generate_chunk_id(text)
    
    assert id1 == id2, "Hash must be deterministic"
    assert len(id1) == 64, "SHA-256 hex digest should be 64 characters"

def test_process_data_structure():
    """Verify the transformation from raw dict to list of enriched chunks."""
    ingested_data = {
        "title": "German Rules",
        "content": "## Word Order\nRules go here.\n## Verbs\nEnding list."
    }
    
    result = process_data(ingested_data)
    
    # Assertions
    assert len(result) == 2
    assert result[0]["metadata"]["source_title"] == "German Rules" # type: ignore
    assert result[0]["metadata"]["section"] == "Word Order" # type: ignore
    assert result[1]["metadata"]["section"] == "Verbs" # type: ignore
    assert result[1]["metadata"]["index"] == 1 # type: ignore
    assert "id" in result[0]
    assert "content" in result[0]

def test_chunk_content_empty_input():
    """Edge case: ensure empty strings or no headers don't crash the pipeline."""
    assert _chunk_content("") == []
    
    single_line = "Just a sentence with no headers."
    chunks = _chunk_content(single_line)
    assert len(chunks) == 1
    assert chunks[0] == single_line
