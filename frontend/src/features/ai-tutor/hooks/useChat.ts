import {useQuery} from '@tanstack/react-query';
import {tutorApi} from '../api';
export function useConversations(){return useQuery({queryKey:['conversations'],queryFn:tutorApi.list})}
export function useConversation(id:string|null){return useQuery({queryKey:['conversation',id],queryFn:()=>tutorApi.detail(id!),enabled:!!id})}
