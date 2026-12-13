/* Refresh only the reference package under docs/brand; never writes static/ or templates/. */
const {chromium}=require('playwright');
const fs=require('fs/promises');
const path=require('path');
const crypto=require('crypto');
const base=__dirname;
const checkedAt=new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Prague',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
async function save(name,data){const dest=path.join(base,name);await fs.mkdir(path.dirname(dest),{recursive:true});await fs.writeFile(dest,data);}
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 const context=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
 const page=await context.newPage();
 await page.goto('https://digitalnilektori.cz/',{waitUntil:'networkidle'});
 const urls=await page.locator('header a').evaluateAll(a=>a.map(x=>({text:x.innerText.trim(),url:x.href})));
 const css=await page.evaluate(()=>[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules].map(r=>({url:s.href,css:r.cssText}))}catch{return []}}));
 await save('sources/brand-rules.json',JSON.stringify(css.filter(x=>x.css.includes('@font-face')||x.css.includes('--bricks-color-')&&x.css.startsWith(':root')),null,2));
 const samples=[];
 const targets=[{name:'home',url:page.url()},...['Kurzy','Kontakt'].map(text=>({name:text==='Kurzy'?'courses':'contact',url:urls.find(x=>x.text===text)?.url})).filter(x=>x.url)];
 for(const target of targets){
  await page.goto(target.url,{waitUntil:'networkidle'});
  if(target.name==='home'){
   for(let y=0;y<8000;y+=650){await page.evaluate(y=>scrollTo(0,y),y);await page.waitForTimeout(100);}
   await page.evaluate(()=>scrollTo(0,0)); await page.waitForTimeout(500);
  }
  const sample=await page.evaluate(()=>{
   const style=e=>{let s=getComputedStyle(e);return {tag:e.tagName,text:e.innerText?.trim().slice(0,100),fontFamily:s.fontFamily,fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,letterSpacing:s.letterSpacing,color:s.color,background:s.backgroundColor,border:s.border,borderRadius:s.borderRadius,padding:s.padding,textTransform:s.textTransform}};
   return {url:location.href,title:document.title,viewport:{width:innerWidth,height:innerHeight},fonts:[...document.fonts].map(x=>({family:x.family,weight:x.weight,status:x.status})),elements:[...document.querySelectorAll('h1,h2,h3,p,.bricks-button,header a')].filter(e=>e.getBoundingClientRect().width).map(style),images:[...document.images].map(e=>({src:e.currentSrc,alt:e.alt,source:e.getAttribute('data-src')||e.src,filter:getComputedStyle(e).filter})),body:style(document.body)};
  });
  samples.push(sample);
  await page.screenshot({path:path.join(base,'sources',target.name+'-desktop.png'),fullPage:true});
 }
 await page.goto(targets[0].url,{waitUntil:'networkidle'});
 const firstButton=page.locator('.bricks-button').first();
 const buttonStyle=()=>firstButton.evaluate(e=>{let s=getComputedStyle(e);return {color:s.color,background:s.backgroundColor,border:s.border,boxShadow:s.boxShadow,outline:s.outline}});
 const states={normal:await buttonStyle()};
 await firstButton.hover();await page.waitForTimeout(350);states.hover=await buttonStyle();
 await page.mouse.move(0,0);await firstButton.focus();await page.waitForTimeout(350);states.focus=await buttonStyle();
 await page.setViewportSize({width:390,height:844});
 await page.screenshot({path:path.join(base,'sources/home-mobile.png'),fullPage:true});
 const mobile=await page.locator('h1,h2').evaluateAll(a=>a.slice(0,4).map(e=>({text:e.innerText,fontSize:getComputedStyle(e).fontSize,lineHeight:getComputedStyle(e).lineHeight})));
 await save('sources/site-observations.json',JSON.stringify({checkedAt,source:'https://digitalnilektori.cz/',pages:samples,firstButtonStates:states,mobileHeadings:mobile},null,2));
 const assets=[
  ['logo/digitalni-lektori.svg',samples[0].images.find(x=>x.alt==='digitalnilektori.cz').src],
  ['logo/website-footer-mark.svg',samples[0].images.filter(x=>x.alt==='digitalnilektori.cz').at(-1).src],
  ['fonts/nunito-sans-v15-latin-ext-600.woff2','https://digitalnilektori.cz/wp-content/uploads/2025/02/nunito-sans-v15-latin-ext-600.woff2'],
  ['fonts/open-sans-v40-latin-ext-regular.woff2','https://digitalnilektori.cz/wp-content/uploads/2025/02/open-sans-v40-latin-ext-regular.woff2'],
  ['fonts/NunitoSans-OFL.txt','https://raw.githubusercontent.com/google/fonts/main/ofl/nunitosans/OFL.txt'],
  ['fonts/OpenSans-OFL.txt','https://raw.githubusercontent.com/google/fonts/main/ofl/opensans/OFL.txt'],
  ...[['hvezda usmev hodiny','star'],['sipka','arrow'],['kocka','cat'],['taska','bag'],['knihy','books']].map(([alt,name])=>{
   let a=samples[0].images.find(x=>x.alt===alt);return ['illustrations/'+name+'.webp',a?.src.startsWith('http')?a.src:a?.source];
  })
 ];
 const manifest=[];
 for(const [file,url] of assets){
  if(!url||!['https://digitalnilektori.cz/','https://raw.githubusercontent.com/google/fonts/'].some(prefix=>url.startsWith(prefix)))throw Error('Missing source: '+file);
  const response=await context.request.get(url);if(!response.ok())throw Error(url+' '+response.status());
  const data=await response.body();await save(file,data);
  manifest.push({file,sourceUrl:url,downloadedAt:checkedAt,contentType:response.headers()['content-type'],bytes:data.length,sha256:crypto.createHash('sha256').update(data).digest('hex')});
 }
 await save('sources/asset-manifest.json',JSON.stringify(manifest,null,2));
 console.log(JSON.stringify({pages:targets,assets:manifest,headings:samples.map(x=>({url:x.url,elements:x.elements.filter(e=>/^H/.test(e.tag)).slice(0,4)})),button:states,mobile},null,2));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
