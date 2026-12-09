import {api} from '../../lib/api-client';
import type {Assessment,AssessmentSummary,Attempt,AttemptResult,Answer} from './types';
import type {Document} from '../../types';
export const assessmentsApi={
 list:()=>api.get<AssessmentSummary[]>('/assessments'),
 generate:(payload:{topic_submission_id:string;mode:'general_knowledge'|'document_grounded';document_ids:string[]})=>api.post<{id:string;status:string}>('/assessments/generate',payload),
 get:(id:string)=>api.get<Assessment>(`/assessments/${id}`),
 study:(id:string)=>api.get<Assessment>(`/assessments/${id}/study`),
 retry:(id:string)=>api.post<{id:string;status:string}>(`/assessments/${id}/retry`,{}),
 start:(id:string)=>api.post<Attempt>(`/assessments/${id}/attempts`,{}),
 submit:(id:string,answers:Answer[])=>api.post<AttemptResult>(`/attempts/${id}/submit`,{answers}),
 result:(id:string)=>api.get<AttemptResult>(`/attempts/${id}/results`),
};
export const documentsApi={
 list:()=>api.get<Document[]>('/documents'),
 upload:(form:FormData)=>api.upload<{document:Document;job_id:string}>('/documents',form),
 status:(id:string)=>api.get<{id:string;document_id:string;status:string;attempts:number;error_message:string|null}>(`/ingestion-jobs/${id}`),
};
