from app01.database.supabase_client import supabase
import re

def fetch_document_text(document_id:int):

    response=(supabase.table("documents")
    .select("id,extracted_text")
    .eq("id", document_id)
    .execute()
    )
    if not response.data:
        raise ValueError("Document not found")

    extracted_text=response.data[0]["extracted_text"]

    if not extracted_text:
        raise ValueError("Document has no text")
    return extracted_text

def clean_text(text:str):
    text = re.sub(r"[^\w\s.,!?;:'\"()/<>=+\-#%&]", "", text)
    text = re.sub(r"\s+", " ", text)
    text=text.strip()
    return text


def create_chunks(text:str,chunk_size:int=500,overlap:int=50):

    sentences=re.split(r'(?<=[.!?])\s+', text)

    chunks=[]
    current_chunk=[]
    current_word_count=0

    for sentence in sentences:
        sentence_words=sentence.split()
        sentence_word_count=len(sentence_words)

        if current_word_count + sentence_word_count > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))

            overlap_words = " ".join(current_chunk).split()[-overlap:]

            current_chunk = overlap_words
            current_word_count = len(overlap_words)

        current_chunk.extend(sentence_words)
        current_word_count += sentence_word_count

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


def store_chunks(document_id:int,chunks:list):

    supabase.table("document_chunks").delete().eq(
        "document_id", document_id
    ).execute()

    records=[]

    for index, chunk in enumerate(chunks):
        records.append({
            "document_id": document_id,
            "chunk_index": index,
            "content": chunk
        })
        response = supabase.table("document_chunks").insert(records).execute()

        return response.data

def process_document_chunks(document_id: int):
    raw_text = fetch_document_text(document_id)
    cleaned_text = clean_text(raw_text)
    chunks = create_chunks(cleaned_text)
    stored_chunks = store_chunks(document_id, chunks)
    return {
        "document_id": document_id,
        "total_chunks": len(stored_chunks),
        "chunks": stored_chunks
    }


