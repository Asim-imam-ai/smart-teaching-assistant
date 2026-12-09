import {api} from '../../lib/api-client';
import type {Progress,Recommendation} from '../../types';
export interface LearningProfile {student_id:string;preferred_language:string;objectives:string[]}
export const progressApi={
 list:()=>api.get<Progress[]>('/students/me/progress'),
 recommendations:()=>api.get<Recommendation[]>('/students/me/recommendations'),
 rebuild:()=>api.post<Progress[]>('/students/me/progress/rebuild',{}),
 profile:()=>api.get<LearningProfile>('/students/me/profile'),
 updateProfile:(payload:{preferred_language:string;objectives:string[]})=>api.put<LearningProfile>('/students/me/profile',payload)
};
