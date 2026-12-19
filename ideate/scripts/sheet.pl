# Drawing helpers for ideate concept sheets (A3 landscape SVG, 1 sheet unit = 1 mm).
# Use: require './src/sheet.pl'; then view(), shapes, dims, balloons, notes, sheet().
# view/shape/dimension arguments are in real mm; txt/note/bal-label positions are in sheet mm.
package main;
use strict; use warnings; use utf8; use Math::Trig; use MIME::Base64;
our ($o,$X0,$Y0,$S,$FL)=('',0,0,1,1);  # output, view origin on the sheet, scale, flip (1 or -1)
our (@T,@B);                          # text and balloon boxes, for the overlap check
sub view{($X0,$Y0,$S,$FL)=@_}      # sheet = X0 + FL*h*S , Y0 - v*S
sub P{my($h,$v)=@_;($X0+$FL*$h*$S,$Y0-$v*$S)}
sub f{map{sprintf"%.2f",$_}@_}
our %C=(gap=>"fill:#fff;stroke:none",nylon=>'fill:#d9e4ee;stroke:#1d3d5c;stroke-width:.3',alu=>'fill:#c9c9c9;stroke:#222;stroke-width:.3',
 tube=>'fill:#55585c;stroke:#111;stroke-width:.25',shell=>'fill:#f0d77a;stroke:#7a6010;stroke-width:.25',shellb=>'fill:#8cc3c9;stroke:#1b5f66;stroke-width:.25',
 brass=>'fill:#e3bb62;stroke:#6b4c0c;stroke-width:.3',part=>'fill:#b7dcb1;stroke:#2c6b25;stroke-width:.3',void=>'fill:#fff;stroke:#1d3d5c;stroke-width:.25',
 win=>'fill:#a8dcf5;stroke:#146a94;stroke-width:.3',oring=>'fill:#111;stroke:none',pot=>'fill:#f2b5a7;stroke:#963a24;stroke-width:.25',
 hose=>'fill:#f7f2e2;stroke:#6b5c2a;stroke-width:.3',ref=>'fill:none;stroke:#888;stroke-width:.2;stroke-dasharray:2 1',
 cl=>'fill:none;stroke:#b02020;stroke-width:.15;stroke-dasharray:5 1 1 1',wire=>'fill:none;stroke:#c03a8e;stroke-width:.5',
 thin=>'fill:none;stroke:#111;stroke-width:.2',fov=>'fill:#ffe68a;fill-opacity:.35;stroke:#c49a00;stroke-width:.2;stroke-dasharray:2 1',fair=>'fill:#e9eef3;stroke:#1d3d5c;stroke-width:.25;stroke-dasharray:1.5 .7',
 scr=>'fill:#8a8f95;stroke:#111;stroke-width:.15');
sub poly{my($s,@p)=@_;$o.="<path style='$C{$s}' d='M".join('L',map{join',',f(P(@$_))}@p)."Z'/>\n"}
sub line{my($s,@p)=@_;$o.="<path style='$C{$s};fill:none' d='M".join('L',map{join',',f(P(@$_))}@p)."'/>\n"}
sub rect{my($s,$a,$b,$c,$d,$r)=@_;my($x1,$y1)=P($a,$b);my($x2,$y2)=P($c,$d);my($x,$y)=($x1<$x2?$x1:$x2,$y1<$y2?$y1:$y2);
 $r=($r||0)*$S;$o.=sprintf "<rect style='$C{$s}' x='%.2f' y='%.2f' width='%.2f' height='%.2f' rx='%.2f'/>\n",$x,$y,abs($x2-$x1),abs($y2-$y1),$r}
sub circ{my($s,$h,$v,$r)=@_;my($x,$y)=P($h,$v);$o.=sprintf "<circle style='$C{$s}' cx='%.2f' cy='%.2f' r='%.2f'/>\n",$x,$y,$r*$S}
sub txt{my($x,$y,$t,$sz,$a,$w,$rot)=@_;$sz||=2.6;$a||='start';$w||='normal';my$r=$rot?" transform='rotate($rot $x $y)'":'';
 push @T,[$x,$y,$t,$sz,$a,$w,$rot||0];$t=~s/&/&amp;/g;$t=~s/</&lt;/g;$o.=sprintf "<text x='%.2f' y='%.2f' font-size='$sz' text-anchor='$a' font-weight='$w'$r>%s</text>\n",$x,$y,$t}
sub title{my($h,$v,$t)=@_;my($x,$y)=P($h,$v);txt($x,$y,$t,3.6,'middle','bold')}
sub dh{my($a,$b,$v,$ext,$t)=@_;my($x1,$y)=P($a,$v);my($x2)=P($b,$v);($x1,$x2)=($x2,$x1) if $x1>$x2;my(undef,$ye)=P($a,$ext);
 $o.=sprintf "<path style='fill:none;stroke:#333;stroke-width:.15' d='M%.2f,%.2fV%.2fM%.2f,%.2fV%.2f'/><path style='stroke:#333;stroke-width:.18' marker-start='url(#a)' marker-end='url(#a)' d='M%.2f,%.2fH%.2f'/>\n",$x1,$ye,$y+($y<$ye?-1:1),$x2,$ye,$y+($y<$ye?-1:1),$x1,$y,$x2;
 txt(($x1+$x2)/2,$y-.8,$t,2.5,'middle')}
sub dv{my($a,$b,$h,$ext,$t)=@_;my($x,$y1)=P($h,$a);my(undef,$y2)=P($h,$b);my($xe)=P($ext,$a);($y1,$y2)=($y2,$y1) if $y1>$y2;
 $o.=sprintf "<path style='fill:none;stroke:#333;stroke-width:.15' d='M%.2f,%.2fH%.2fM%.2f,%.2fH%.2f'/><path style='stroke:#333;stroke-width:.18' marker-start='url(#a)' marker-end='url(#a)' d='M%.2f,%.2fV%.2f'/>\n",$xe,$y1,$x+($x<$xe?-1:1),$xe,$y2,$x+($x<$xe?-1:1),$x,$y1,$y2;
 txt($x-.8,($y1+$y2)/2,$t,2.5,'middle','normal',-90)}
sub bal{my($n,$h,$v,$sx,$sy)=@_;my($x,$y)=P($h,$v);push @B,[$sx,$sy,$n];$o.=sprintf "<path style='stroke:#333;stroke-width:.18' d='M%.2f,%.2fL%.2f,%.2f'/><circle cx='%.2f' cy='%.2f' r='.5'/><circle cx='%.2f' cy='%.2f' r='2.7' style='fill:#fff;stroke:#333;stroke-width:.25'/>\n",$x,$y,$sx,$sy,$x,$y,$sx,$sy;txt($sx,$sy+1,$n,3,'middle','bold')}
sub arc{my($cz,$cy,$r,$a1,$a2)=@_;map{my$t=deg2rad($a1+($a2-$a1)*$_/24);[$cz+$r*cos($t),$cy+$r*sin($t)]}0..24}
# label in view coordinates
sub lab{my($h,$v,$t,$sz,$a)=@_;my($x,$y)=P($h,$v);txt($x,$y,$t,$sz||2.3,$a||'middle')}
# notes block in sheet mm; returns the y for the next block
sub note{my($x,$y,$h,@l)=@_;txt($x,$y,$h,3.4,'start','bold');for(@l){$y+=4.15;txt($x,$y,$_,2.45)}$y+8}
# labelled box for block and wiring diagrams, in sheet mm
sub box{my($s,$x,$y,$w,$h,$a,$b)=@_;$o.="<rect style='$C{$s}' x='$x' y='$y' width='$w' height='$h' rx='1'/>\n";
 txt($x+$w/2,$y+$h/2+($b?-1:.9),$a,2.3,'middle','bold');txt($x+$w/2,$y+$h/2+3.2,$b,2.1,'middle') if $b}
# embed a PNG or JPEG (the person's sketch or photo), fitted into a w x h box, in sheet mm
sub image{my($file,$x,$y,$w,$h)=@_;open my$F,'<:raw',$file or die "$file: $!";local$/;my$d=<$F>;
 my$m=$d=~/^\x89PNG/?'png':$d=~/^\xff\xd8/?'jpeg':die "$file: not PNG or JPEG\n";
 $o.="<image x='$x' y='$y' width='$w' height='$h' preserveAspectRatio='xMidYMid meet' href='data:image/$m;base64,".encode_base64($d,'')."'/>\n"}
# warns about text that leaves the border or touches other text, a balloon or the title block (estimated widths)
sub check{my@b;my$n=0;
 for(@T){my($x,$y,$t,$sz,$a,$w,$rot)=@$_;next if $t!~/\S/;
  my$l=length($t)*$sz*($w eq 'bold'?.54:.48);my$x0=$a eq 'middle'?$x-$l/2:$a eq 'end'?$x-$l:$x;
  push @b,$rot?[$x-$sz*.75,$y-$l/2,$x+$sz*.2,$y+$l/2,"'$t'"]:[$x0,$y-$sz*.75,$x0+$l,$y+$sz*.2,"'$t'"]}
 push @b,[$$_[0]-2.7,$$_[1]-2.7,$$_[0]+2.7,$$_[1]+2.7,"balloon $$_[2]",$$_[2]] for @B;
 for my$i(0..$#b){my$p=$b[$i];
  if($$p[0]<7||$$p[1]<7||$$p[2]>413||$$p[3]>290){warn "CHECK: $$p[4] crosses the border\n";$n++}
  if($$p[2]>290&&$$p[3]>268){warn "CHECK: $$p[4] is in the title block\n";$n++}
  for my$q(@b[$i+1..$#b]){next if defined$$q[5]&&$$p[4] eq "'$$q[5]'"&&$$p[0]>$$q[0]&&$$p[2]<$$q[2]&&$$p[1]>$$q[1]&&$$p[3]<$$q[3];
   if($$p[0]<$$q[2]&&$$q[0]<$$p[2]&&$$p[1]<$$q[3]&&$$q[1]<$$p[3]){warn "CHECK: $$p[4] overlaps $$q[4]\n";$n++}}}
 $n}
# finish a sheet: sheet(file=>'X_1.svg',project=>'PROJECT',title=>'part',n=>1,of=>1,scale=>'Scale as shown at A3',date=>'YYYY-MM-DD',rev=>'A')
sub sheet{my%a=(n=>1,of=>1,scale=>'Scale as shown at A3',rev=>'A',status=>'PRELIMINARY, for layout approval. Not for manufacture.',@_);
 defined$a{$_} or die "sheet: $_ missing\n" for qw(file title date);
 my$c=check();my$b=$o;$o='';
 my$h="<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 420 297' width='420mm' height='297mm' font-family='Arial,Helvetica,sans-serif' fill='#111'><defs><marker id='a' viewBox='0 0 6 6' refX='6' refY='3' markerWidth='11' markerHeight='11' orient='auto-start-reverse'><path d='M0,1.8L6,3L0,4.2Z' fill='#333'/></marker></defs><rect width='420' height='297' fill='#fff'/><rect x='6' y='6' width='408' height='285' style='fill:none;stroke:#111;stroke-width:.5'/>\n";
 $o.="<rect x='290' y='268' width='124' height='23' style='fill:#fff;stroke:#111;stroke-width:.35'/><path style='stroke:#111;stroke-width:.35' d='M290,279.5H414'/>\n";
 txt(293,275.5,($a{project}?"$a{project}: ":'').$a{title},4,'start','bold');
 txt(293,284,"Sheet $a{n} of $a{of}  |  $a{scale}  |  mm  |  $a{date}  |  rev $a{rev}",2.8);txt(293,288.5,$a{status},2.8);
 open my$F,'>:raw:encoding(UTF-8)',$a{file} or die "$a{file}: $!";print $F $h.$b.$o."</svg>\n";close$F;
 print "$a{file}: ".($c?"$c layout warnings":'no layout warnings')."\n";$o='';@T=();@B=()}
1;
