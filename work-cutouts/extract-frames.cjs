// Lossless rectangular exports from the already transparent group cutouts.
// Install pngjs, or point DELUX_PNG_TOOLS to a local module exporting PNG.
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const { PNG } = require(process.env.DELUX_PNG_TOOLS || 'pngjs')
const work = __dirname
const out = path.join(work,'frames')
const browser = path.resolve(work,'../dist/media/works/frames')
const digest = buffer => crypto.createHash('sha256').update(buffer).digest('hex')
const paintings = {
  23:[
    ['Ёлка с жемчужинами','Светлая рельефная ёлка с золотой звездой и жемчужинами в золотой раме.'],
    ['Олень в прыжке','Белый олень в прыжке среди золотых звёзд и рельефных мазков.'],
    ['Снеговик в золотистом шарфе','Рельефный снеговик в шапке и золотистом шарфе рядом с маленькой ёлкой.'],
    ['Интерьерная картина с жемчугом','Интерьерная картина с жемчугом — птица с оранжевой грудкой на ветке с белыми бусинами.'],
    ['Два бокала','Два тонких бокала с золотистыми деталями, украшенные светлым бантом.']
  ],
  25:[
    ['Заснеженная ель','Зелёная ель под снегом с большой золотой звездой на верхушке.'],
    ['Белый олень','Профиль белого оленя с длинными золотыми рогами.'],
    ['Ёлочные шары','Три рельефных ёлочных шара розового, шалфейного и кремового цвета.'],
    ['Снеговик в вязаной шапке','Снеговик с морковным носом в шалфейной шапке и шарфе.'],
    ['Пуансеттия','Рельефная красная пуансеттия со светлыми лепестками и золотистой серединой.'],
    ['Зимний дом','Заснеженный дом с освещёнными окнами, елями и золотистой луной.']
  ]
}
function components(im, threshold) {
  const { width:w,height:h,data }=im
  const cells=new Uint8Array(w*h), queue=new Int32Array(w*h), found=[]
  for(let i=0;i<cells.length;i++) cells[i]=data[i*4+3]>threshold
  for(let start=0;start<cells.length;start++){
    if(!cells[start]) continue
    let head=0,end=1,left=w,top=h,right=-1,bottom=-1
    queue[0]=start;cells[start]=0
    while(head<end){
      const n=queue[head++],x=n%w,y=Math.floor(n/w)
      left=Math.min(left,x);top=Math.min(top,y);right=Math.max(right,x);bottom=Math.max(bottom,y)
      for(let v=Math.max(0,y-1);v<=Math.min(h-1,y+1);v++)
        for(let u=Math.max(0,x-1);u<=Math.min(w-1,x+1);u++){
          const i=v*w+u
          if(cells[i]){cells[i]=0;queue[end++]=i}
        }
    }
    // The framed works exceed 160,000 pixels. Tiny disconnected alpha flecks
    // at the edges are never interpreted as their own paintings.
    if(end>=12000) found.push({left,top,right,bottom,pixels:end})
  }
  return found
}
const intersects=(a,b)=>a.left<=b.right&&b.left<=a.right&&a.top<=b.bottom&&b.top<=a.bottom
const contains=(a,b)=>a.left<=b.left&&a.right>=b.right&&a.top<=b.top&&a.bottom>=b.bottom
function boundsToBox(b){return {x:b.left,y:b.top,width:b.right-b.left+1,height:b.bottom-b.top+1}}
function inReadingOrder(boxes){
  const rows=[]
  for(const b of [...boxes].sort((a,b)=>a.top-b.top)){
    const row=rows.find(list=>b.top<=Math.min(...list.map(r=>r.bottom)))
    if(row)row.push(b);else rows.push([b])
  }
  return rows.flatMap(row=>row.sort((a,b)=>a.left-b.left))
}
function cropBox(b,others,w,h){
  const pad=7
  const r={left:Math.max(b.left-pad,0),top:Math.max(b.top-pad,0),right:Math.min(b.right+pad,w-1),bottom:Math.min(b.bottom+pad,h-1)}
  for(const o of others){
    if(o===b)continue
    if(o.bottom>=r.top&&o.top<=r.bottom){
      if(o.left>b.right)r.right=Math.min(r.right,Math.floor((b.right+o.left)/2))
      if(o.right<b.left)r.left=Math.max(r.left,Math.floor((o.right+b.left)/2)+1)
    }
    if(o.right>=r.left&&o.left<=r.right){
      if(o.top>b.bottom)r.bottom=Math.min(r.bottom,Math.floor((b.bottom+o.top)/2))
      if(o.bottom<b.top)r.top=Math.max(r.top,Math.floor((o.bottom+b.top)/2)+1)
    }
  }
  if(!contains(r,b)||others.some(o=>o!==b&&intersects(r,o)))throw Error('Ambiguous crop')
  return boundsToBox(r)
}
fs.mkdirSync(out,{recursive:true});fs.mkdirSync(browser,{recursive:true})
const manifest={schema_version:1,coordinate_system:'Original group PNG coordinates in pixels, from the top left. Rectangles use x, y, width, height.',
  export_method:'Lossless RGBA row copies. One 8-connected nonzero-alpha frame per crop with up to 7 px of clearance. Nearby frames share the available gap. No resampling, regenerated pixels, masking or retouching.',
  groups:[],items:[]}
for(const source_id of [23,25]){
  const file=source_id+'.png',bytes=fs.readFileSync(path.join(work,file)),im=PNG.sync.read(bytes)
  const all=components(im,0),ordered=inReadingOrder(all),opaque=components(im,127)
  if(ordered.length!==paintings[source_id].length||opaque.length!==ordered.length)throw Error('Unexpected artwork count')
  manifest.groups.push({source_id,file,width:im.width,height:im.height,sha256:digest(bytes),count:all.length})
  ordered.forEach((frame,index)=>{
    const id=source_id+'-'+String(index+1).padStart(2,'0'), [title,alt]=paintings[source_id][index]
    const box=cropBox(frame,all,im.width,im.height)
    const cropped=new PNG({width:box.width,height:box.height})
    for(let y=0;y<box.height;y++){
      const start=((box.y+y)*im.width+box.x)*4
      im.data.copy(cropped.data,y*box.width*4,start,start+box.width*4)
    }
    const result=PNG.sync.write(cropped,{colorType:6,bitDepth:8})
    const check=PNG.sync.read(result)
    if(!check.data.equals(cropped.data)||
      components(check,0).length!==1||components(check,127).length!==1)throw Error('Pixel or silhouette check failed for '+id)
    for(let y=0;y<box.height;y++){
      const start=((box.y+y)*im.width+box.x)*4
      if(!check.data.subarray(y*box.width*4,(y+1)*box.width*4).equals(im.data.subarray(start,start+box.width*4)))throw Error('Source pixel mismatch')
    }
    const filename=id+'.png'
    fs.writeFileSync(path.join(out,filename),result);fs.copyFileSync(path.join(out,filename),path.join(browser,filename))
    manifest.items.push({id,source_id,order:index+1,title,alt,width:box.width,height:box.height,
      source_bounds:boundsToBox(frame),crop_bounds:box,file:'frames/'+filename,src:'media/works/frames/'+filename,bytes:result.length,sha256:digest(result)})
  })
}
const json=JSON.stringify(manifest,null,2)+'\n'
fs.writeFileSync(path.join(work,'frames.json'),json);fs.writeFileSync(path.join(browser,'frames.json'),json)
console.log(manifest.items.map(x=>x.id+' '+x.width+'×'+x.height).join(', '))
