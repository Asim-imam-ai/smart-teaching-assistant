# from typing import List
# from uuid import uuid4
# from fastapi import APIRouter,Depends,File,Form,HTTPException,UploadFile,status

# from ai.document_ingestion_service import ingest_documents
# from schemas.response_schema import MessageResponseSchema
# from routes.auth_routes import authenticate_user

# router=APIRouter(prefix="/documents",tags=["Documents"])

# @router.post(
#     "/upload",
#     response_model=MessageResponseSchema,
#     status_code=status.HTTP_201_CREATED
# )
# async def upload_documents(
#     files:List[UploadFile]=File(...),
#     grade:int=Form(...),
#     current_user=Depends(authenticate_user)
# )->MessageResponseSchema:

#     if not files:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="No files uploaded"
#         )

#     for file in files:
#         if file.content_type!="application/pdf":
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"Invalid file type: {file.filename}"
#             )

#     try:
#         await ingest_documents(
#             uploaded_files=files,
#             role=current_user.get("role"),
#             doc_id=str(uuid4()),
#             grade=grade
#         )

#     except Exception as error:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(error)
#         )

#     return MessageResponseSchema(
#         message="Documents uploaded and indexed successfully"
#     )


# from typing import List
# from uuid import uuid4

# from fastapi import (
#     APIRouter,
#     Depends,
#     File,
#     Form,
#     HTTPException,
#     UploadFile,
#     status
# )

# from ai.document_ingestion_service import (
#     ingest_documents
# )

# from schemas.response_schema import (
#     MessageResponseSchema
# )

# from routes.auth_routes import (
#     authenticate_user
# )


# router = APIRouter(
#     prefix="/documents",
#     tags=["Documents"]
# )


# @router.post(
#     "/upload",
#     response_model=MessageResponseSchema,
#     status_code=status.HTTP_201_CREATED
# )
# async def upload_documents(
#     files: List[UploadFile] = File(...),
#     grade: int = Form(...),
#     current_user=Depends(authenticate_user)
# ):
#     """
#     Upload PDF documents.
#     """

#     if not files:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="No files uploaded"
#         )

#     for file in files:

#         if file.content_type != "application/pdf":

#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"{file.filename} is not a PDF file"
#             )

#     doc_id = str(uuid4())

#     await ingest_documents(
#         uploaded_files=files,
#         role=current_user["role"],
#         doc_id=doc_id,
#         grade=grade
#     )

#     return MessageResponseSchema(
#         message="Documents uploaded successfully"
#     )


from uuid import uuid4

from fastapi import (APIRouter,Depends,File,Form,HTTPException,UploadFile,status)
    

from ai.document_ingestion_service import ingest_documents
from schemas.response_schema import MessageResponseSchema
from routes.auth_routes import authenticate_user

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    response_model=MessageResponseSchema,
    status_code=status.HTTP_201_CREATED
)
async def upload_documents(
    grade: int = Form(..., description="The grade level for these documents"),
    # Typing as 'list' forces Swagger UI to render the native multi-file upload button
    files: list = File(..., description="Select one or more PDF files to upload"),
    current_user: dict = Depends(authenticate_user)
):
    """
    Upload and index multiple PDF documents via Swagger UI.
    """

    # 1. Ensure the files list isn't empty
    if not files or len(files) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files uploaded"
        )

    # 2. Enforce strict PDF validation for every file in the list
    for file in files:
        # Safety check: ensure it's an UploadFile object
        if not isinstance(file, UploadFile):
            continue
            
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type: '{file.filename or 'Unnamed file'}' is not a PDF file."
            )

    # 3. Extract user role safely (handles dict or object profiles)
    user_role = (
        current_user.get("role") 
        if isinstance(current_user, dict) 
        else getattr(current_user, "role", None)
    )
    
    if not user_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User role verification failed. Action denied."
        )

    # Generate a unique batch document ID
    doc_id = str(uuid4())

    # 4. Process the ingestion pipeline
    try:
        await ingest_documents(
            uploaded_files=files,
            role=user_role,
            doc_id=doc_id,
            grade=grade
        )
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during document ingestion: {str(error)}"
        )

    return MessageResponseSchema(
        message="Documents uploaded successfully"
    )