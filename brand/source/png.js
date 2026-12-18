const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
const jobs=[['mark-night.svg','avatar-night-1024.png',1024],['mark-light.svg','avatar-light-1024.png',1024],['mark-small-night.svg','favicon-32.png',32],['mark-tiny-night.svg','favicon-16.png',16],['mark-night.svg','apple-touch-icon-180.png',180]];
for(const [src,out,s] of jobs){await p.setViewportSize({width:s,height:s});
await p.setContent(`<style>*{margin:0}svg{display:block;width:${s}px;height:${s}px}</style>`+fs.readFileSync(process.argv[2]+'/'+src,'utf8'));
await p.screenshot({path:process.argv[2]+'/'+out});}
await b.close();})();
