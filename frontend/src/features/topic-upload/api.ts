import {api} from '../../lib/api-client';
import type {Topic} from '../../types';
export type TopicCreate={title:string;subject:string;grade_level:string;topics:string[];difficulty:'easy'|'mixed'|'hard';language:string;mcq_count:number;organization_id?:string|null;course_id?:string|null};
export const topicApi={
 create:(data:TopicCreate)=>api.post<Topic>('/topics',data),
 list:()=>api.get<Topic[]>('/topics'),
 extract:(file:File)=>{const form=new FormData();form.append('file',file);return api.upload<{topics:string[];note:string}>('/documents/extract-topics',form)},
};
