#!/bin/bash
# usage: strip.sh out name...: join screenshots side by side
. "$(dirname "$0")/config.sh"; cd work/shots; o=$1; shift; swift - "$o" "$@" <<'S'
import AppKit
let a=CommandLine.arguments.dropFirst(); let o=a.first!; let im=a.dropFirst().compactMap{NSImage(contentsOfFile:$0+"_s.png")}
let w=im.map{$0.representations[0].pixelsWide}, h=im.map{$0.representations[0].pixelsHigh}.max()!
let r=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w.reduce(0,+)+6*(w.count-1),pixelsHigh:h,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:r); var x=0
for(i,m) in im.enumerated(){m.draw(in:NSRect(x:x,y:0,width:w[i],height:h));x+=w[i]+6}
try! r.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:o+".png"))
S
