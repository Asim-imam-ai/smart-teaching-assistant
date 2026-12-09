import {test,expect} from '@playwright/test';
test('unauthenticated visitor sees login page',async({page})=>{await page.goto('/dashboard');await expect(page.getByRole('heading',{name:'Welcome back'})).toBeVisible()});
