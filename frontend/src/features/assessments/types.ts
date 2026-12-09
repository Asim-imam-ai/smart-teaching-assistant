export type QuestionKind='mcq'|'short'|'long';
export type AssessmentStatus='queued'|'processing'|'completed'|'failed';
export interface Question {id:string;kind:QuestionKind;position:number;question:string;options:string[]|null;topic:string;correct_index:number|null;model_answer:string|null;explanation:string|null;marking_points:string[]|null;sources:{document_id:string;chunk_id:string;page_number:number|null}[]}
export interface Assessment {id:string;title:string;mode:string;status:AssessmentStatus;questions:Question[];created_at:string}
export interface Attempt {id:string;assessment_id:string;status:string}
export interface Answer {question_id:string;selected_index?:number|null;text_answer?:string|null}
export interface AttemptQuestionResult {question_id:string;kind:QuestionKind;selected_index:number|null;text_answer:string|null;is_correct:boolean|null;correct_index:number|null;model_answer:string|null;explanation:string|null;marking_points:string[]|null;review_status:string}
export interface AttemptResult {id:string;assessment_id:string;status:string;mcq_correct:number|null;mcq_total:number|null;submitted_at:string|null;questions:AttemptQuestionResult[]}

export interface AssessmentSummary {id:string;title:string;subject:string;mode:string;status:string;mcq_count:number;created_at:string}
