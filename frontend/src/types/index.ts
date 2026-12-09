export type UUID=string;
export type Role='user'|'admin';
export interface User {id:UUID; email:string; display_name:string; platform_role:Role; status:string; created_at:string}
export interface Organization {id:UUID; name:string; slug:string; status:string; created_at:string}
export interface Membership {id:UUID; organization_id:UUID; user_id:UUID; role:'admin'|'teacher'|'student'; status:string; created_at:string}
export interface Course {id:UUID; organization_id:UUID; teacher_id:UUID; title:string; subject:string; grade_level:string; is_active:boolean; created_at:string}
export interface Topic {id:UUID; owner_id:UUID; organization_id:string|null; course_id:string|null; title:string; subject:string; grade_level:string; topics:string[]; difficulty:'easy'|'mixed'|'hard'; language:string; mcq_count:number; status:string; created_at:string}
export interface Document {id:UUID; owner_id:UUID; organization_id:string|null; course_id:string|null; filename:string; size_bytes:number; visibility:string; status:string; created_at:string}
export interface Approval {id:UUID; assessment_id:UUID; course_id:UUID; organization_id:UUID; requested_by:UUID; reviewed_by:UUID|null; status:string; comment:string|null; created_at:string; reviewed_at:string|null}
export interface Progress {topic_title:string; course_id:string|null; answered:number; correct:number; mastery_score:number; updated_at:string}
export interface Recommendation {topic:string; reason:string; difficulty:string; priority:string}
