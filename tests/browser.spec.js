const {test,expect}=require('@playwright/test');
const path=require('path');
test.beforeEach(async({page})=>{await page.goto('file://'+path.resolve('index.html'))});
test('dashboard and scenario calculations',async({page})=>{
 await expect(page.locator('#price')).toHaveText(/^\$/);
 const initial=await page.locator('#price').innerText();
 await page.locator('#scenario').selectOption('-0.0007');
 await expect(page.locator('#price')).not.toHaveText(initial);
 await expect(page.locator('#line')).toHaveAttribute('points',/.+,/);
});
test('paper trades, validation and persistence',async({page})=>{
 await page.locator('#buy').click();
 await expect(page.locator('#positions')).toContainText('SPY');
 await expect(page.locator('#equity')).toHaveText('$10,000.00');
 await page.reload();
 await expect(page.locator('#positions')).toContainText('SPY');
 await page.locator('#qty').fill('999999');
 await page.locator('#buy').click();
 await expect(page.locator('#trade')).toContainText('insufficient');
 await page.locator('#qty').fill('1');
 await page.locator('#sell').click();
 await expect(page.locator('#positions')).toBeEmpty();
 await expect(page.locator('#cash')).toHaveText('Cash: $10,000.00');
 await page.locator('#sell').click();
 await expect(page.locator('#trade')).toContainText('insufficient');
});
test('backtest matches buy and hold and rejects invalid capital',async({page})=>{
 const expected=await page.evaluate(()=>{const a=series('SPY');return money(10000*a[a.length-1]/a[0])});
 await expect(page.locator('#ending')).toHaveText(expected);
 await page.locator('#strategy').selectOption('ma');
 await page.locator('#run').click();
 await expect(page.locator('#risk')).toContainText('Max drawdown');
 await page.locator('#capital').fill('-1');
 await page.locator('#run').click();
 await expect(page.locator('#ending')).toHaveText('Invalid capital');
});
test('watchlist persists and removes assets',async({page})=>{
 await page.locator('#watch').click();
 await page.locator('#watch').click();
 await expect(page.locator('#watchlist p')).toHaveCount(1);
 await page.reload();
 await expect(page.locator('#watchlist')).toContainText('SPY');
 await page.getByRole('button',{name:'Remove'}).click();
 await expect(page.locator('#watchlist')).toContainText('No assets');
});
test('mobile viewport and no runtime errors',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.setViewportSize({width:375,height:812});await page.reload();
 await expect(page.locator('h1')).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy();
 await page.locator('#buy').click();expect(errors).toEqual([]);
});
