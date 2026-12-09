import {api} from '../../lib/api-client';
import type {Approval} from '../../types';
export const teacherApi={
 queue:(courseId:string)=>api.get<Approval[]>(`/teacher/assessment-drafts?course_id=${encodeURIComponent(courseId)}`),
 submitForReview:(assessment_id:string)=>api.post<Approval>('/teacher/assessment-drafts',{assessment_id}),
 approve:(id:string,comment:string)=>api.post<Approval>(`/teacher/assessment-drafts/${id}/approve`,{comment}),
 reject:(id:string,comment:string)=>api.post<Approval>(`/teacher/assessment-drafts/${id}/reject`,{comment}),
};
