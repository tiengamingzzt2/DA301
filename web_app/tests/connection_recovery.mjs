import assert from 'node:assert/strict';
// Optional browser regression: install Playwright and its Chromium browser in the test environment.
const {chromium}=await import(process.env.DA301_PLAYWRIGHT_MODULE || 'playwright');
const browser=await chromium.launch({headless:true,...(process.env.DA301_TEST_BROWSER ? {executablePath:process.env.DA301_TEST_BROWSER}:{})});
const source=process.env.DA301_TEST_URL || 'http://127.0.0.1:3000/';
async function fixture(){
const ctx=await browser.newContext();const page=await ctx.newPage();
await page.addInitScript(()=>{
const original=window.fetch.bind(window);window.__catalogMode='hang';window.__catalogRequests=0;
window.fetch=(input,options)=>{
if(!String(input).includes('/api/datasets'))return original(input,options);
window.__catalogRequests++;
if(window.__catalogMode==='ready')return Promise.resolve(new Response(JSON.stringify({datasets:[{id:'De_07',label:'Bộ chuẩn Đề 07',history_rows:48480,year:2025}],upload_max_bytes:4200000}),{headers:{'Content-Type':'application/json'}}));
return new Promise((resolve,reject)=>{const abort=()=>reject(new DOMException('Aborted','AbortError'));if(options?.signal?.aborted)abort();else options?.signal?.addEventListener('abort',abort,{once:true});});
};});
await page.clock.install();await page.goto(source);await page.waitForFunction(()=>window.__catalogRequests===1);return {ctx,page};}
try {
let f=await fixture();
for(let n=1;n<=4;n++){
await f.page.clock.runFor(20100);
if(n<4){await f.page.clock.runFor(1600);await f.page.waitForFunction(n=>window.__catalogRequests===n,n+1);}
}
await f.page.getByText('Máy chủ chưa kết nối',{exact:true}).waitFor();
assert.equal(await f.page.evaluate(()=>window.__catalogRequests),4);
assert(!(await f.page.getByRole('button',{name:'Chạy Agent (4 Skills)',exact:true}).isEnabled()));
console.log('PASS: hanging request times out, four bounded attempts, visible failure, run stays disabled');
await f.page.evaluate(()=>window.__catalogMode='ready');await f.page.getByRole('button',{name:'Thử kết nối lại',exact:true}).click();
await f.page.getByText('API sẵn sàng',{exact:true}).waitFor();assert(await f.page.getByRole('button',{name:'Chạy Agent (4 Skills)',exact:true}).isEnabled());
console.log('PASS: manual retry recovers without page reload');await f.ctx.close();
f=await fixture();await f.page.evaluate(()=>window.__catalogMode='ready');await f.page.getByRole('button',{name:'Thử kết nối lại',exact:true}).click();
await f.page.getByText('API sẵn sàng',{exact:true}).waitFor();await f.page.clock.runFor(85000);
assert(await f.page.getByText('API sẵn sàng',{exact:true}).isVisible());assert.equal(await f.page.evaluate(()=>window.__catalogRequests),2);
console.log('PASS: retry cancels the previous attempt; stale failure cannot overwrite ready');await f.ctx.close();
}finally{await browser.close();}
