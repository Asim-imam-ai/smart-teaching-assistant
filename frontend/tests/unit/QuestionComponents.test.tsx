import {render,screen,fireEvent} from '@testing-library/react';
import {describe,it,expect,vi} from 'vitest';
import {MCQQuestion} from '../../src/features/assessments/components/MCQQuestion';
import type {Question} from '../../src/features/assessments/types';
const question:Question={id:'question-1',kind:'mcq',position:0,question:'What do plants absorb during photosynthesis?',topic:'Biology',options:['Sunlight','Salt','Plastic','Sand'],correct_index:null,model_answer:null,explanation:null,marking_points:null,sources:[]};
describe('MCQQuestion',()=>{it('only emits an answer after student selection',()=>{const onSelect=vi.fn();render(<MCQQuestion question={question} onSelect={onSelect}/>);expect(screen.queryByText(/Correct option/)).not.toBeInTheDocument();fireEvent.click(screen.getByText('Sunlight'));expect(onSelect).toHaveBeenCalledWith(0)})});
