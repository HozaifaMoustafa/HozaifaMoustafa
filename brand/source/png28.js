const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const dir=process.argv[2];
for(const [src,base] of [['mark-small-night.svg','mark-28-night'],['mark-small-light.svg','mark-28-light']]){
 for(const s of [1,2,3]){const p=await b.newPage({viewport:{width:28,height:28},deviceScaleFactor:s});
  await p.setContent('<style>*{margin:0}svg{display:block;width:28px;height:28px}</style>'+fs.readFileSync(dir+'/'+src,'utf8'));
  await p.screenshot({path:`${dir}/${base}${s>1?'@'+s+'x':''}.png`});await p.close();}}
await b.close();})();
