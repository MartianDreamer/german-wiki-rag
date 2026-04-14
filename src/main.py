import os
import logging
from dotenv import load_dotenv
from google import genai
from google.genai import types
from ingestion import read_cheatsheet_file
from processing import process_data
from vector_store import VectorStore

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def generate_answer(store: VectorStore, question: str) -> str:
    results = store.query(question, n_results=3)
    context_list = results.get("documents", [[]])[0]
    context_text = "\n-------\n".join(context_list)

    response = store.genai_client.models.generate_content(
        model='gemini-3.1-flash-lite-preview', # Matches your list
        contents=f"Question: {question}\n\nContext snippets:\n{context_text}",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are an expert German grammar tutor. Use the provided context "
                "to answer accurately. If the answer isn't there, say you don't know."
            ),
            temperature=0.1
        )
    )
    return response.text

def main():
    load_dotenv()
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    for m in client.models.list():
        print(f"Model: {m}") 
    store = VectorStore()

    # ETL Pipeline
    try:
        logger.info("Extracting data...")
        raw_data = read_cheatsheet_file()
        chunks = process_data(raw_data)
        store.upsert_chunks(chunks)
    except Exception as e:
        logger.error(f"ETL Pipeline crashed: {e}")
        return

    print("\n" + "="*50)
    print("GERMAN RAG READY (Google GenAI SDK)")
    print("="*50)

    while True:
        query = input("Ask a question: ").strip()
        if query.lower() in ["exit", "quit"]: break
        if not query: continue

        print("\n[Thinking...]")
        print(f"\nAnswer:\n{generate_answer(store, query)}\n")
        print("-" * 50)

if __name__ == "__main__":
    main()