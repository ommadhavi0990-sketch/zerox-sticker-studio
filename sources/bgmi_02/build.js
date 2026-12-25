// config.json पढ़कर engine.js (असली, बिना बदलाव वाला source) चलाता है
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
process.chdir(__dirname);
const C=JSON.parse(fs.readFileSync('config.json','utf8'));
let s=fs.readFileSync('engine.js','utf8');
const rep=(a,b)=>{s=s.split(a).join(b)};
const esc=x=>String(x).replace(/\\/g,'\\\\').replace(/'/g,"\\'");
rep("fs.readFileSync('node_modules/@fontsource/'+p)","fs.readFileSync('fonts/'+path.basename(p))");
rep("const O='#FF7A00',D='#E85400',G='#FFC233',S='#EDEDED',K='#0B0806'",
 `const O='${C.colors.orange}',D='${C.colors.deep_orange}',G='${C.colors.gold}',S='${C.colors.silver}',K='${C.colors.black}'`);
const n=C.name,a=esc(n.first),m=esc(n.middle),z=esc(n.last);
const map={"'ZEROX BGMI STORE'":`'${a} ${m} ${z}'`,"'ZEROX BGMI '":`'${a} ${m} '`,"'BGMI STORE'":`'${m} ${z}'`,"'ZEROX '":`'${a} '`,"'ZEROX'":`'${a}'`,"'STORE'":`'${z}'`};
s=s.replace(/'ZEROX BGMI STORE'|'ZEROX BGMI '|'BGMI STORE'|'ZEROX '|'ZEROX'|'STORE'/g,k=>map[k]);
s="const path=require('path');\n"+s;
fs.writeFileSync('.run.js',s);
try{execFileSync(process.execPath,['.run.js',C.logo,C.dm,String(C.sticker)],{stdio:'inherit'})}
finally{fs.rmSync('.run.js',{force:true});fs.rmSync('fr3',{recursive:true,force:true})}
