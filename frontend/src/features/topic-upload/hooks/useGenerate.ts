import {useMutation} from '@tanstack/react-query';
import {topicApi} from '../api';
import {assessmentsApi} from '../../assessments/api';
export function useGenerate(){return useMutation({mutationFn:async(input:{topic:Parameters<typeof topicApi.create>[0];mode:'general_knowledge'|'document_grounded';document_ids:string[]})=>{
 const submission=await topicApi.create(input.topic);
 const result=await assessmentsApi.generate({topic_submission_id:submission.id,mode:input.mode,document_ids:input.document_ids});
 return result;
 }});}
