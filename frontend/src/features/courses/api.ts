import {api} from '../../lib/api-client';
import type {Course,Organization,Membership} from '../../types';
export const coursesApi={
 list:()=>api.get<Course[]>('/courses'),
 organizations:()=>api.get<Organization[]>('/organizations'),
 memberships:()=>api.get<Membership[]>('/organizations/me/memberships'),
 create:(payload:{organization_id:string;title:string;subject:string;grade_level:string;teacher_id?:string})=>api.post<Course>('/courses',payload),
 enroll:(courseId:string,student_id:string)=>api.post(`/courses/${courseId}/enrollments`,{student_id}),
 addMember:(organizationId:string,user_id:string,role:'admin'|'teacher'|'student')=>api.post<Membership>(`/organizations/${organizationId}/members`,{user_id,role}),
 createOrganization:(name:string)=>api.post<Organization>('/organizations',{name}),
};
