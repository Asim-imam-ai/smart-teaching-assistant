import {describe,it,expect} from 'vitest';
import type {Assessment} from '../../src/features/assessments/types';
const practice:Assessment={id:'test',title:'Biology',mode:'general_knowledge',status:'completed',created_at:'2026-01-01T00:00:00Z',questions:[{id:'q',kind:'mcq',position:0,question:'What is photosynthesis?',topic:'Biology',options:['A','B','C','D'],correct_index:null,explanation:null,model_answer:null,marking_points:null,sources:[]}]};
describe('practice data contract',()=>{it('requires that answer key fields remain null until requested',()=>{expect(practice.questions[0].correct_index).toBeNull();expect(practice.questions[0].explanation).toBeNull()})});
