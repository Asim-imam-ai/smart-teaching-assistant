import {api} from '../../lib/api-client';
export interface Conversation {id:string;owner_id:string;course_id:string|null;title:string;status:string;created_at:string;updated_at:string}
export interface Source {document_id?:string;chunk_id?:string;page_number?:number|null;filename?:string}
export interface Message {id:string;conversation_id:string;role:'user'|'assistant'|'system';content:string;sources:Source[];created_at:string}
export interface ConversationDetail extends Conversation {messages:Message[]}
export interface ChatResponse {conversation_id:string;message_id:string;answer:string;sources:Source[];source_mode:string}
export const tutorApi={
 list:()=>api.get<Conversation[]>('/chat/conversations'),
 create:(payload:{course_id:string|null;title:string})=>api.post<Conversation>('/chat/conversations',payload),
 detail:(id:string)=>api.get<ConversationDetail>(`/chat/conversations/${id}`),
 send:(id:string,message:string,document_ids:string[]=[])=>api.post<ChatResponse>(`/chat/conversations/${id}/messages`,{message,document_ids}),
};
