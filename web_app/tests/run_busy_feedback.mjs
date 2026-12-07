import assert from 'node:assert/strict';
const {chromium}=await import(process.env.DA301_PLAYWRIGHT_MODULE || 'playwright');
const b=await chromium.launch({headless:true,...(process.env.DA301_TEST_BROWSER ? {executablePath:process.env.DA301_TEST_BROWSER}:{})});
try{const page=await b.newPage({viewport:{width:1440,height:900}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.route('**/api/datasets',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({datasets:[{id:'De_07',label:'Bộ chuẩn Đề 07',history_rows:48480,year:2025}],upload_max_bytes:4200000})}));
await page.route('**/api/run',r=>r.fulfill({contentType:'text/event-stream',body:'data: '+JSON.stringify({kind:'error',message:'Agent đang xử lý một lượt khác. Hãy thử lại sau khi lượt đó kết thúc.'})+'\n\n'}));
await page.goto(process.env.DA301_TEST_URL||'http://127.0.0.1:3000/');await page.getByText('API sẵn sàng',{exact:true}).waitFor();
const run=page.getByRole('button',{name:'Chạy Agent (4 Skills)',exact:true});await run.scrollIntoViewIfNeeded();await run.click();
const alert=page.getByRole('alert',{name:'Lỗi lượt chạy',exact:true});await alert.waitFor();
assert((await alert.innerText()).includes('Mở tab của phiên đó'));assert(await run.isEnabled());
const pos=await alert.boundingBox(),button=await run.boundingBox();assert(pos.y>button.y&&pos.y-button.y<110);
assert.equal(await page.getByRole('button',{name:'Tải gói kết quả ZIP',exact:true}).count(),0);
assert.deepEqual(errors,[]);console.log('PASS: server busy is visible directly beside run controls, explains how to resolve, button remains usable, no fake results or page errors');
}finally{await b.close()}
