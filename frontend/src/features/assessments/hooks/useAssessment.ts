import {useQuery} from '@tanstack/react-query';
import {assessmentsApi} from '../api';
export function useAssessment(id:string){return useQuery({queryKey:['assessment',id],queryFn:()=>assessmentsApi.get(id),enabled:!!id,refetchInterval:query=>['queued','processing'].includes(query.state.data?.status??'')?2000:false})}
