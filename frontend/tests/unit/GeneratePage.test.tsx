import {QueryClient,QueryClientProvider} from '@tanstack/react-query';
import {MemoryRouter} from 'react-router-dom';
import {render,screen,fireEvent,waitFor,cleanup} from '@testing-library/react';
import {describe,it,expect,vi,beforeEach,afterEach} from 'vitest';
import GeneratePage from '../../src/features/topic-upload/pages/GeneratePage';

const mockNavigate=vi.fn();
const mockMutateAsync=vi.fn();
const mockDocumentsList=vi.fn();

vi.mock('react-router-dom',async()=>{
 const actual=await vi.importActual<typeof import('react-router-dom')>('react-router-dom');
 return {...actual,useNavigate:()=>mockNavigate};
});

vi.mock('../../src/features/courses/hooks/useCourses',()=>({
 useCourses:()=>({data:[]}),
}));

vi.mock('../../src/features/topic-upload/hooks/useGenerate',()=>({
 useGenerate:()=>({
  mutateAsync:mockMutateAsync,
  isPending:false,
  error:null,
 }),
}));

vi.mock('../../src/features/assessments/api',async()=>{
 const actual=await vi.importActual<typeof import('../../src/features/assessments/api')>('../../src/features/assessments/api');
 return {
  ...actual,
  documentsApi:{
   ...actual.documentsApi,
   list:()=>mockDocumentsList(),
  },
 };
});

function renderPage(){
 const queryClient=new QueryClient({defaultOptions:{queries:{retry:false}}});
 return render(
  <QueryClientProvider client={queryClient}>
   <MemoryRouter>
    <GeneratePage/>
   </MemoryRouter>
  </QueryClientProvider>
 );
}

describe('GeneratePage',()=>{
 afterEach(()=>{
  cleanup();
 });
 beforeEach(()=>{
  vi.clearAllMocks();
  mockDocumentsList.mockResolvedValue([
   {
    id:'doc-1',
    owner_id:'user-1',
    organization_id:null,
    course_id:null,
    filename:'Machine_Learning_Fundamentals_RAG_Reference_30_Pages.pdf',
    size_bytes:1024,
    visibility:'private',
    status:'indexed',
    created_at:'2026-12-08T00:00:00Z',
   },
  ]);
  mockMutateAsync.mockResolvedValue({id:'assess-1',status:'queued'});
 });

 it('requires topics in general_knowledge mode',()=>{
  renderPage();
  const button=screen.getByRole('button',{name:/Generate assessment/i});
  expect(button).toBeDisabled();

  const textarea=screen.getByPlaceholderText(/Photosynthesis/i);
  fireEvent.change(textarea,{target:{value:'Photosynthesis'}});
  expect(button).toBeEnabled();
 });

 it('enables Generate assessment when an indexed PDF is selected in document_grounded mode without manual topics',async()=>{
  renderPage();
  const button=screen.getByRole('button',{name:/Generate assessment/i});
  expect(button).toBeDisabled();

  const selects=screen.getAllByRole('combobox');
  const sourceModeSelect=selects[3];
  fireEvent.change(sourceModeSelect,{target:{value:'document_grounded'}});

  const checkbox=await screen.findByRole('checkbox',{name:/Machine_Learning_Fundamentals_RAG_Reference_30_Pages\.pdf/i});
  expect(button).toBeDisabled();

  fireEvent.click(checkbox);
  expect(button).toBeEnabled();

  fireEvent.click(button);
  await waitFor(()=>expect(mockMutateAsync).toHaveBeenCalledWith({
   topic:{
    title:'My revision practice',
    subject:'Biology',
    grade_level:'8',
    topics:['Machine Learning Fundamentals RAG Reference 30 Pages'],
    difficulty:'mixed',
    language:'en',
    mcq_count:10,
    course_id:null,
   },
   mode:'document_grounded',
   document_ids:['doc-1'],
  }));
  expect(mockNavigate).toHaveBeenCalledWith('/assessments/assess-1');
 });
});
