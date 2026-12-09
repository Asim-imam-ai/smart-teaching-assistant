import {createBrowserRouter,Navigate} from 'react-router-dom';
import {RequireAuth,RequirePlatformAdmin,RequireTeacher} from '../components/common/RequireAuth';
import {AppShell} from '../components/layout/AppShell';
import LoginPage from '../features/auth/pages/LoginPage';
import RegisterPage from '../features/auth/pages/RegisterPage';
import DashboardPage from '../features/student-dashboard/pages/DashboardPage';
import CoursesPage from '../features/courses/pages/CoursesPage';
import GeneratePage from '../features/topic-upload/pages/GeneratePage';
import AssessmentsPage from '../features/assessments/pages/AssessmentsPage';
import AssessmentPage from '../features/assessments/pages/AssessmentPage';
import TutorPage from '../features/ai-tutor/pages/TutorPage';
import ProgressPage from '../features/learning-progress/pages/ProgressPage';
import SettingsPage from '../features/learning-progress/pages/SettingsPage';
import TeacherPage from '../features/teacher/pages/TeacherPage';
import AdminPage from '../features/admin/pages/AdminPage';
export const router=createBrowserRouter([
 {path:'/login',element:<LoginPage/>}, {path:'/register',element:<RegisterPage/>},
 {element:<RequireAuth/>,children:[{element:<AppShell/>,children:[
  {index:true,element:<Navigate to="/dashboard" replace/>},
  {path:'/dashboard',element:<DashboardPage/>}, {path:'/courses',element:<CoursesPage/>},
  {path:'/generate',element:<GeneratePage/>}, {path:'/assessments',element:<AssessmentsPage/>},
  {path:'/assessments/:id',element:<AssessmentPage/>}, {path:'/tutor',element:<TutorPage/>},
  {path:'/progress',element:<ProgressPage/>}, {path:'/settings',element:<SettingsPage/>},
  {element:<RequireTeacher/>,children:[{path:'/teacher',element:<TeacherPage/>}]},
  {element:<RequirePlatformAdmin/>,children:[{path:'/admin',element:<AdminPage/>}]},
 ]}]},
 {path:'*',element:<Navigate to="/dashboard" replace/>}
]);
