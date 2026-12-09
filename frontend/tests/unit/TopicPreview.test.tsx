import {render,screen} from '@testing-library/react';
import {describe,it,expect} from 'vitest';
import {TopicPreview} from '../../src/features/topic-upload/components/TopicPreview';
describe('TopicPreview',()=>{it('renders submitted topics',()=>{render(<TopicPreview topics={['Photosynthesis','Respiration']}/>);expect(screen.getByText('Photosynthesis')).toBeInTheDocument();expect(screen.getByText('Respiration')).toBeInTheDocument()});it('handles an empty list',()=>{render(<TopicPreview topics={[]}/>);expect(screen.getByText(/No valid topics/i)).toBeInTheDocument()})});
