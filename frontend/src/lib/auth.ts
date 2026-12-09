import type {User} from '../types';
/** Access and CSRF tokens are deliberately held only in process memory. */
let accessToken:string|null=null;
let csrfToken:string|null=null;
let currentUser:User|null=null;
export const session={
 get token(){return accessToken}, get csrf(){return csrfToken},get user(){return currentUser},
 update(data:{access_token:string;csrf_token:string;user:User}){accessToken=data.access_token;csrfToken=data.csrf_token;currentUser=data.user},
 clear(){accessToken=null;csrfToken=null;currentUser=null},
};
export type AuthPayload={access_token:string;csrf_token:string;expires_in:number;token_type:string;user:User};
