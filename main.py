from fastapi import FastAPI, UploadFile, File, HTTPException
from app01.database.supabase_client import supabase
from app01.services.document_service import upload_document
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/documents/upload")
async def upload_document_api(file: UploadFile = File(...)):

    result = await upload_document(file)

    return {
        "message": "Document uploaded successfully",
        "document": result
    }

@app.get("/documents")
def get_all_documents():
    try:
        response = supabase.table("documents") \
            .select("*") \
            .order("upload_date") \
            .execute()

        return {
            "total": len(response.data),
            "documents": response.data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch documents: {str(e)}"
        )

@app.get("/documents/{document_id}")
def get_document_by_id(document_id: int):

    try:
        response = supabase.table("documents") \
            .select("*") \
            .eq("id", document_id) \
            .execute()

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        return {
            "document": response.data[0]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch document: {str(e)}"
        )