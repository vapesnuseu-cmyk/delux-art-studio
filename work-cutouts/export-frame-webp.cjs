// Export lossless browser previews and verify every nontransparent pixel after decoding.
const fs=require('node:fs'),path=require('node:path'),{spawnSync}=require('node:child_process'),crypto=require('node:crypto')
const {PNG}=require(process.env.DELUX_PNG_TOOLS||'pngjs')
const ffmpeg=process.env.DELUX_FFMPEG||'ffmpeg'
const out=path.resolve(__dirname,'../dist')
const manifestPath=path.join(__dirname,'frames.json')
const data=JSON.parse(fs.readFileSync(manifestPath,'utf8'))
function run(args){const r=spawnSync(ffmpeg,['-hide_banner','-loglevel','error','-nostdin',...args],{maxBuffer:24*1024*1024});if(r.error||r.status!==0)throw Error(String(r.error||r.stderr));return r.stdout}
for(const item of data.items){
  const pngFile=path.join(out,item.src),preview=item.src.replace(/\.png$/,'.webp'),webp=path.join(out,preview)
  run(['-y','-i',pngFile,'-pix_fmt','bgra','-c:v','libwebp','-lossless','1','-compression_level','6','-frames:v','1',webp])
  const png=PNG.sync.read(fs.readFileSync(pngFile)), decoded=run(['-i',webp,'-frames:v','1','-pix_fmt','rgba','-f','rawvideo','pipe:1'])
  if(decoded.length!==png.data.length)throw Error('Incorrect preview dimensions')
  let visibleDiff=0,hiddenDiff=0
  for(let i=0;i<decoded.length;i+=4){
    if(decoded[i+3]!==png.data[i+3])throw Error('Alpha mismatch in '+preview)
    if(decoded[i]!==png.data[i]||decoded[i+1]!==png.data[i+1]||decoded[i+2]!==png.data[i+2]){
      if(decoded[i+3])visibleDiff++;else hiddenDiff++
    }
  }
  if(visibleDiff)throw Error(preview+' contains altered visible pixels')
  const bytes=fs.readFileSync(webp)
  Object.assign(item,{preview_src:preview,preview_bytes:bytes.length,preview_sha256:crypto.createHash('sha256').update(bytes).digest('hex')})
  console.log(item.id,bytes.length,'bytes','alpha and visible RGB identical','transparent RGB changes',hiddenDiff)
}
const json=JSON.stringify(data,null,2)+'\n'
fs.writeFileSync(manifestPath,json);fs.writeFileSync(path.join(out,'media/works/frames/frames.json'),json)
