import {Link} from 'react-router-dom';
import {Plus,BookOpenText} from 'lucide-react';
import {useCourses} from '../hooks/useCourses';
import {CourseCard} from '../components/CourseCard';
import {PageHeader,Button,Spinner,ErrorNotice,EmptyState} from '../../../components/ui';
export default function CoursesPage(){const {data:courses=[],isLoading,error}=useCourses();return <><PageHeader title="My courses" description="Everything you are learning and teaching, in one place." action={<Link to="/generate"><Button><Plus size={17}/>Generate practice</Button></Link>}/>{isLoading?<Spinner/>:error?<ErrorNotice error={error}/>:courses.length===0?<EmptyState title="No courses yet" description="An institution teacher or administrator can enroll you. You can still generate private practice questions." action={<Link to="/generate" className="btn-primary"><BookOpenText size={17}/>Start private practice</Link>}/>:<div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">{courses.map(c=><CourseCard key={c.id} course={c}/>)}</div>}</>}
