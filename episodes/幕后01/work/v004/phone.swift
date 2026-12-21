import AppKit
import Foundation
let rgb = CGColorSpaceCreateDeviceRGB()
func c(_ n:Int,_ a: CGFloat=1)->CGColor{
  CGColor(red:CGFloat(n>>16&255)/255, green:CGFloat(n>>8&255)/255,blue:CGFloat(n&255)/255,alpha:a)
}
let k=3
let g=CGContext(data:nil,width:720*k,height:1280*k,bitsPerComponent:8,bytesPerRow:0,space:rgb,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
g.translateBy(x:0,y:CGFloat(k*1280))
g.scaleBy(x:CGFloat(k),y:CGFloat(-k))
func path(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ r:CGFloat)->CGPath{
 CGPath(roundedRect:CGRect(x:x,y:y,width:w,height:h),cornerWidth:r,cornerHeight:r,transform:nil)
}
func paint(_ p:CGPath,_ color:CGColor){
 g.addPath(p);g.setFillColor(color);g.fillPath()
}
func metal(_ p:CGPath,_ colors:[Int],_ start:CGPoint,_ stop:CGPoint){
 g.saveGState();g.addPath(p);g.clip()
 let ramp=CGGradient(colorsSpace:rgb,colors:colors.map{c($0)} as CFArray,locations:nil)!
 g.drawLinearGradient(ramp,start:start,end:stop,options:[.drawsBeforeStartLocation,.drawsAfterEndLocation]);g.restoreGState()
}
let bounds=path(0,0,720,1280,0)
paint(bounds,c(0x061020,0.65))
let shade=CGGradient(colorsSpace:rgb,colors:[c(0x030913,0.85),c(0x07101d,0.01),c(0x07101d,0.05),c(0x050c19,0.90)] as CFArray,locations:[0,0.33,0.63,0.95])!
g.drawLinearGradient(shade,start:.zero,end:CGPoint(x:0,y:1280),options:[.drawsAfterEndLocation])
// The 486x864 original sits inside a taller display. Keep the optics and the gesture bar outside the picture.
let frame=path(105,124,510,952,59)
g.saveGState();g.setShadow(offset:CGSize(width:6,height:-10),blur:CGFloat(27*k),color:c(0x000000,0.8));paint(frame,c(0x06060b));g.restoreGState()
metal(frame,[0x7e858d,0xf0f4ff,0x8995a4,0x596168,0x96999f,0xe7dccc,0x929291,0xb6bfcd,0x4b5260,0xc0d2e1,0x8d959e],CGPoint(x:100,y:136),CGPoint(x:573,y:1064))
metal(path(107,126,506,948,57),[0x323c4b,0x98abb9,0x3e4553,0xb9b8bb,0x535668],CGPoint(x:106,y:140),CGPoint(x:601,y:994))
paint(path(109,128,502,944,55),c(0x05060a))
paint(path(111,130,498,940,53),c(0x101219))
paint(path(112,131,496,938,52),c(0x030409))
for x in [105,611] { for y in [224,974] {paint(path(CGFloat(x),CGFloat(y),4,4,0),c(0x4e5664))}}
func features(_ mask:Bool) {
 let island=path(305,142,110,22,11)
 let bar=path(291,1049,138,5,2.5)
 paint(island,mask ? c(0xffffff) : c(0x05060a))
 paint(bar,mask ? c(0xffffff) : c(0xf1f4fa))
 if !mask {
  paint(path(391,146,14,14,7),c(0x1c252e));paint(path(392,147,12,12,6),c(0x040910))
  paint(path(394,149,8,8,4),c(0x142341));paint(path(395,149.8,3,3,1.5),c(0x456e9b))
 }
}
let glass=path(117,136,486,928,47)
g.setBlendMode(.clear)
paint(glass,c(0))
g.setBlendMode(.normal)
features(false)
let data=NSBitmapImageRep(cgImage:g.makeImage()!).representation(using:.png,properties:[:])!
try data.write(to:URL(fileURLWithPath:"work/v004/phone@3x.png"))
g.setBlendMode(.copy)
paint(bounds,c(0xffffff))
paint(glass,c(0x000000))
features(true)
try NSBitmapImageRep(cgImage:g.makeImage()!).representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"work/v004/mask.png"))
