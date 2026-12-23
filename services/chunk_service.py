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

def clean_text(text: str):

    pattern = r"[^\w\s.,!?;:'\"()/<>=+\-#%&]"
    removed_characters = re.findall(pattern, text)
    special_char_count = len(removed_characters)
    text = re.sub(pattern, "", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    return text, special_char_count, removed_characters


def create_chunks(text:str,chunk_size:int,overlap:int):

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
    cleaned_text, special_char_count,removed_characters = clean_text(raw_text)
    total_words = len(cleaned_text.split())
    chunks = create_chunks(cleaned_text,chunk_size=500,overlap=50)
    stored_chunks = store_chunks(document_id, chunks)
    return {
        "document_id": document_id,
        "total_words": total_words,
        "special_characters_removed": special_char_count,
        "removed_characters": removed_characters,
        "total_chunks": len(stored_chunks),
        "chunk_word_counts": [
            len(chunk.split()) for chunk in chunks
        ],
        "chunks": stored_chunks
    }


