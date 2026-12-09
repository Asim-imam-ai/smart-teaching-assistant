from uuid import UUID
from fastapi import APIRouter, UploadFile, File, Form, status
from app.api.dependencies import CurrentUser, DbSession
from app.ingestion.validation import read_validated_file
from app.ingestion.topic_extractor import extract_topic_lines
from app.schemas.documents import DocumentResponse,DocumentUploadResponse,TopicsExtracted
from app.services.document_service import DocumentService

router=APIRouter(prefix="/documents",tags=["documents"])

@router.post("/extract-topics",response_model=TopicsExtracted)
async def extract_topics(user: CurrentUser, file: UploadFile = File(...)):
    raw,filename,_=await read_validated_file(file)
    from fastapi.concurrency import run_in_threadpool
    topics=await run_in_threadpool(extract_topic_lines,raw,filename)
    return TopicsExtracted(topics=topics)

@router.post("",response_model=DocumentUploadResponse,status_code=status.HTTP_202_ACCEPTED)
async def upload_document(db:DbSession,user:CurrentUser,file:UploadFile=File(...),
                          course_id:UUID|None=Form(None),visibility:str=Form("private")):
    doc,job=await DocumentService(db).upload(user,file,course_id,visibility)
    return DocumentUploadResponse(document=DocumentResponse.model_validate(doc),job_id=job.id)

@router.get("",response_model=list[DocumentResponse])
async def list_documents(db:DbSession,user:CurrentUser):
    return await DocumentService(db).list_owned(user)

@router.get("/{document_id}",response_model=DocumentResponse)
async def get_document(document_id:UUID,db:DbSession,user:CurrentUser):
    return await DocumentService(db).get_accessible(user,document_id)

@router.delete("/{document_id}",status_code=204)
async def delete_document(document_id:UUID,db:DbSession,user:CurrentUser):
    await DocumentService(db).delete(user,document_id)

@router.post("/{document_id}/retry",response_model=DocumentUploadResponse,status_code=202)
async def retry_document(document_id:UUID,db:DbSession,user:CurrentUser):
    doc,job=await DocumentService(db).retry_ingestion(user,document_id)
    return DocumentUploadResponse(document=DocumentResponse.model_validate(doc),job_id=job.id)
