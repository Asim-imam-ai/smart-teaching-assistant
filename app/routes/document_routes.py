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


# from typing import List
# from uuid import uuid4

# from fastapi import (APIRouter, Depends, File, Form, HTTPException, UploadFile, status)

# from ai.document_ingestion_service import ingest_documents
# from schemas.response_schema import MessageResponseSchema
# from routes.auth_routes import authenticate_user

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
#     grade: int = Form(..., description="The grade level for these documents"),
#     files: List[UploadFile] = File(..., description="Select one or more PDF files to upload"),  # ✅ Fixed
#     current_user: dict = Depends(authenticate_user)
# ):
#     """
#     Upload and index multiple PDF documents via Swagger UI.
#     """

#     if not files or len(files) == 0:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="No files uploaded"
#         )

#     for file in files:
#         if not isinstance(file, UploadFile):
#             continue
#         if file.content_type != "application/pdf":
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"Invalid file type: '{file.filename or 'Unnamed file'}' is not a PDF file."
#             )

#     user_role = (
#         current_user.get("role")
#         if isinstance(current_user, dict)
#         else getattr(current_user, "role", None)
#     )

#     if not user_role:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="User role verification failed. Action denied."
#         )

#     doc_id = str(uuid4())

#     try:
#         await ingest_documents(
#             uploaded_files=files,
#             role=user_role,
#             doc_id=doc_id,
#             grade=grade
#         )
#     except Exception as error:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=f"An error occurred during document ingestion: {str(error)}"
#         )

#     return MessageResponseSchema(message="Documents uploaded successfully")


# from typing import Annotated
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

# from ai.document_ingestion_service import ingest_documents
# from routes.auth_routes import authenticate_user
# from schemas.response_schema import MessageResponseSchema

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
#     grade: Annotated[int, Form(...)],
#     files: Annotated[list[UploadFile], File(...)],
#     current_user: dict = Depends(authenticate_user)
# ):
#     """
#     Upload and index multiple PDF documents.
#     """

#     if not files:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="No files uploaded"
#         )

#     for file in files:

#         if not file.filename or not file.filename.lower().endswith(".pdf"):
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"{file.filename or 'Uploaded file'} is not a PDF file"
#             )
#     # for file in files:
#     # if file.filename is not None and not file.filename.lower().endswith(".pdf"):
#     #     raise HTTPException(
#     #         status_code=status.HTTP_400_BAD_REQUEST,
#     #         detail=f"{file.filename} is not a PDF file"
#     #     )

#     user_role = current_user.get("role")

#     if not user_role:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="User role verification failed"
#         )

#     doc_id = str(uuid4())

#     try:
#         await ingest_documents(
#             uploaded_files=files,
#             role=user_role,
#             doc_id=doc_id,
#             grade=grade
#         )

#     except Exception as error:
#         print("Upload Error:", error)

#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail="Failed to upload and process documents"
#         )

#     return MessageResponseSchema(
#         message="Documents uploaded successfully"
#     )


from typing import Annotated
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status
)

from ai.document_ingestion_service import ingest_documents
from routes.auth_routes import authenticate_user
from schemas.response_schema import MessageResponseSchema

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    response_model=MessageResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Upload PDF documents"
)
async def upload_documents(
    grade: Annotated[
        int,
        Form(..., description="Grade level for uploaded PDFs")
    ],

    files: Annotated[
        list[UploadFile],
        File(
            ...,
            description="Upload one or more PDF files"
        )
    ],

    current_user: dict = Depends(authenticate_user)
):
    """
    Upload and process multiple PDF documents.
    """

    # Validate uploaded files
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files uploaded"
        )

    for file in files:

        # Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file has no filename"
            )

        # Validate content type
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{file.filename} is not a PDF file"
            )

    # Validate authenticated user role
    user_role = current_user.get("role")

    if not user_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User role verification failed"
        )

    # Generate document batch ID
    doc_id = str(uuid4())

    try:

        await ingest_documents(
            uploaded_files=files,
            role=user_role,
            doc_id=doc_id,
            grade=grade
        )

    except Exception as error:

        print("Upload Error:", error)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload and process documents"
        )

    finally:
        # Close all uploaded file streams
        for file in files:
            await file.close()

    return MessageResponseSchema(
        message="Documents uploaded successfully"
    )