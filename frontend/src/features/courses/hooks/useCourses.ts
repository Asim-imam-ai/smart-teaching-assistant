import {useQuery} from '@tanstack/react-query';
import {coursesApi} from '../api';
export const useCourses=()=>useQuery({queryKey:['courses'],queryFn:coursesApi.list});
export const useOrganizations=()=>useQuery({queryKey:['organizations'],queryFn:coursesApi.organizations});

export const useMemberships=()=>useQuery({queryKey:['memberships'],queryFn:coursesApi.memberships});
