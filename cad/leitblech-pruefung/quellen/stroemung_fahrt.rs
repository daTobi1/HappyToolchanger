// D3Q19 regularisiert + Smagorinsky, halber Cowl (Symmetrie x=0). lbm STL VARIANTE DX SETTLE AVG OUT THREADS
use std::io::Write;
const C:[[i32;3];19]=[[0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[1,1,0],[-1,-1,0],[1,-1,0],[-1,1,0],[1,0,1],[-1,0,-1],[1,0,-1],[-1,0,1],[0,1,1],[0,-1,-1],[0,1,-1],[0,-1,1]];
const O:[usize;19]=[0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,18,17];
const W:[f32;19]=[1./3.,1./18.,1./18.,1./18.,1./18.,1./18.,1./18.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.,1./36.];
#[derive(Clone,Copy)] struct P(*mut f32); unsafe impl Send for P{} unsafe impl Sync for P{}
impl P{ #[inline(always)] unsafe fn g(&self,i:usize)->f32{*self.0.add(i)} #[inline(always)] unsafe fn s(&self,i:usize,v:f32){*self.0.add(i)=v} }
#[inline(always)] fn feq(i:usize,r:f32,u:[f32;3],uu:f32)->f32{let cu=C[i][0] as f32*u[0]+C[i][1] as f32*u[1]+C[i][2] as f32*u[2]; W[i]*r*(1.+3.*cu+4.5*cu*cu-1.5*uu)}
fn inpoly(p:&[(f64,f64)],x:f64,y:f64)->bool{let mut c=false;let n=p.len();for i in 0..n{let(a,b)=(p[i],p[(i+1)%n]);if (a.1>y)!=(b.1>y)&&x<(b.0-a.0)*(y-a.1)/(b.1-a.1)+a.0{c=!c}}c}
fn main(){
 let a:Vec<String>=std::env::args().collect(); let var=a[2].as_str(); let dx:f64=a[3].parse().unwrap(); let(set,avg):(usize,usize)=(a[4].parse().unwrap(),a[5].parse().unwrap()); let nt:usize=a[7].parse().unwrap();
 let lo=[-28.0f64,-56.0,-37.4]; let hi=[28.0,-20.0,-20.4]; let n:[usize;3]=std::array::from_fn(|k|((hi[k]-lo[k])/dx).round() as usize); let(nx,ny,nz)=(n[0],n[1],n[2]); let nn=nx*ny*nz; let id=|x:usize,y:usize,z:usize|x+nx*(y+ny*z);
 let pc=|k:usize,i:usize|lo[k]+(i as f64+0.5)*dx;
 // STL -> Modellkoordinaten
 let b=std::fs::read(&a[1]).unwrap(); let nf=u32::from_le_bytes(b[80..84].try_into().unwrap()) as usize; let mut t:Vec<[[f64;3];3]>=vec![];
 for f in 0..nf{let o=84+50*f+12; t.push(std::array::from_fn(|v|std::array::from_fn(|k|{let q=o+12*v+4*k; f32::from_le_bytes(b[q..q+4].try_into().unwrap()) as f64})))}
 let mx=|k:usize,s:f64|t.iter().flatten().map(|p|p[k]*s).fold(-1e9,f64::max); let(y1,z0,xa,xb)=(mx(1,1.),-mx(2,-1.),-mx(0,-1.),mx(0,1.)); eprintln!("STL {} Dreiecke, x {:.2}..{:.2}, Hoehe z {:.2}",nf,xa,xb,y1+mx(1,-1.));
 let yv=-55.2; for q in t.iter_mut(){for p in q.iter_mut(){*p=[p[0],p[2]-z0+yv,-(p[1]-y1)-33.5]}}
 let mut hits:Vec<Vec<f64>>=vec![vec![];nx*ny];
 for q in &t{let g=|k:usize|{let v=[q[0][k],q[1][k],q[2][k]];(v.iter().cloned().fold(1e9,f64::min),v.iter().cloned().fold(-1e9,f64::max))}; let(gx,gy)=(g(0),g(1)); if gx.1<lo[0]||gx.0>hi[0]{continue}
  let d=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1]); if d.abs()<1e-12{continue}
  let i0=(((gx.0-lo[0])/dx-1.).max(0.)) as usize; let i1=(((gx.1-lo[0])/dx+1.).max(0.) as usize).min(nx); let j0=(((gy.0-lo[1])/dx-1.).max(0.)) as usize; let j1=(((gy.1-lo[1])/dx+1.).max(0.) as usize).min(ny);
  for j in j0..j1{for i in i0..i1{let(x,y)=(pc(0,i)+1.37e-4,pc(1,j)+2.11e-4); let u=((x-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(y-q[0][1]))/d; let v=((q[1][0]-q[0][0])*(y-q[0][1])-(x-q[0][0])*(q[1][1]-q[0][1]))/d; if u>=0.&&v>=0.&&u+v<=1.{hits[i+nx*j].push(q[0][2]+u*(q[1][2]-q[0][2])+v*(q[2][2]-q[0][2]))}}}}
 let mut s=vec![0u8;nn]; let mut odd=0; for j in 0..ny{for i in 0..nx{let h=&mut hits[i+nx*j]; h.sort_by(|a,b|a.partial_cmp(b).unwrap()); if h.len()%2==1{odd+=1} for w in h.chunks(2){if w.len()==2{for k in 0..nz{let z=pc(2,k); if z>w[0]&&z<w[1]{s[id(i,j,k)]=1}}}}}} eprintln!("ungerade Spalten {}",odd);
 let c0:usize=s.iter().map(|&v|v as usize).sum(); let yh=-48.4;
 let ohne_l=var!="A"&&var!="C"; let ohne_k=var=="G"||var=="C"||var=="D"||var=="F";
 let js=((-35.0-lo[1])/dx) as usize; let s0=s.clone();
 for k in 0..nz{for j in 0..ny{for i in 0..nx{let(x,y,z)=(pc(0,i),pc(1,j),pc(2,k)); let q=id(i,j,k);
  if ohne_l&&x<9.9&&((y>-54.0&&y<yh-1.&&z> -32.7&&z< -28.6)||(y>=yh-1.&&y<yh+0.1&&z> -32.5&&z< -29.7)){s[q]=0}
  if (var=="E"||var=="F"||var=="G")&&x<10.6&&y<yh-0.5&&y>yh-2.4&&z< -28.6&&z> -29.7&&z> -28.6-(y-(yh-2.2)){s[q]=1}
  if ohne_k&&x>15.3&&z> -33.6&&z< -25.0{let l=5.6;let e=0.5; let hit=[-42.2,-38.8].iter().any(|yl|(var!="F"||*yl< -40.)&&inpoly(&[(15.0,yl+0.425+e),(15.0,yl-0.425-e),(20.6+0.3,yl-0.425-e-l*0.7),(20.6+0.3,yl+0.425+e-l*0.7)],x,y))||(var!="F"&&x>19.7&&x<20.8&&y> -49.5&&y< -42.4&&z> -26.6); if hit&&y> -47.2{s[q]=s0[id(i,js,k)]}}
 }}}
 let c1:usize=s.iter().map(|&v|v as usize).sum(); eprintln!("{} Volumenaenderung {:.1} mm3 (halber Cowl)",var,(c1 as f64-c0 as f64)*dx*dx*dx);
 let yn=-34.97; let tip=-35.2;
 let mut typ=vec![0u8;nn]; // 0 fluid 1 fest 2 offen 3 Einlass
 for k in 0..nz{for j in 0..ny{for i in 0..nx{let(x,y,z)=(pc(0,i),pc(1,j),pc(2,k)); let q=id(i,j,k); let r=(x*x+(y-yn)*(y-yn)).sqrt();
  let xs=x; let x=x.abs(); let hot=x<6.65&&(y-yn).abs()<6.&&z>tip+3.2 || z>tip&&z<=tip+3.2&&r<0.5+(z-tip)*0.75; let eddy=x<13.&&y> -22.2&&z> -33.7||x<13.&&y> -25.4&&z> -33.7&&z< -26.; let part=x<10.&&(y-yn).abs()<10.&&z<tip-0.2;
  let geb=x>17.0&&x<26.9&&y> -55.&&y< -15.2&&z> -20.95; let ein=x>17.7&&x<25.4&&y> -48.8&&y< -21.2;
  typ[q]=if ein&&geb{if k==nz-1{3}else{0}}else if s[q]==1||hot||eddy||part||geb{1}else if x<15.&&z> -24.75{1}else if x<15.&&z> -25.{2}else if i==0||i==nx-1||j==0||j==ny-1||k==0||k==nz-1{2}else{0};}}}
 std::fs::write(format!("{}.typ",a[6]),&typ).unwrap(); if set==0{println!("{} {} {}",nx,ny,nz);return}
 let us=0.13f32/20.; let vk:Vec<f32>=a.get(8).map(|t|t.split(',').map(|q|q.parse::<f32>().unwrap()).collect()).unwrap_or(vec![0.,0.]); let vw=[-vk[0]*us,-vk[1]*us]; eprintln!("Wand {:?}",vw); let dt=us as f64*dx*1e-3; let nu=(1.6e-5*dt/(dx*dx*1e-6)) as f32; let tau0=0.5+3.*nu; let uin=-(0.5e-3/212.5e-6) as f32*us; eprintln!("{}x{}x{} tau {} uin {} dt {:.2e} Gesamt {:.1} ms",nx,ny,nz,tau0,uin,dt,dt*1e3*(set+avg) as f64);
 const L:usize=16;
 let mut no=vec![u32::MAX;nn]; let mut fl:Vec<u32>=vec![]; let mut bd:Vec<u32>=vec![];
 for q in 0..nn{if typ[q]==0{no[q]=fl.len() as u32;fl.push(q as u32)}} let nfl=fl.len(); while fl.len()%L!=0{fl.push(fl[nfl-1])} let nf2=fl.len();
 for q in 0..nn{if typ[q]>=2{no[q]=(nf2+bd.len()) as u32;bd.push(q as u32)}} let na=(nf2+bd.len()+15)/16*16; eprintln!("Fluid {} Rand {}",nfl,bd.len());
 let mir:Vec<usize>=(0..19).map(|l|(0..19).find(|&r|C[r][0]== -C[l][0]&&C[r][1]==C[l][1]&&C[r][2]==C[l][2]).unwrap()).collect();
 let mut cb=vec![u32::MAX;nf2/L]; let mut co:Vec<f32>=vec![];
 let mut ix=vec![0u32;19*nf2]; for c in 0..nf2{let q=fl[c] as usize; let(i,j,k)=(q%nx,(q/nx)%ny,q/nx/ny); let me=no[q] as usize; for l in 0..19{let xx=i as i32-C[l][0]; let(y,z)=((j as i32-C[l][1]) as usize,(k as i32-C[l][2]) as usize); let(sq,sl)=if xx<0{(id(0,y,z),mir[l])}else{(id(xx as usize,y,z),l)}; if typ[sq]==1{let(px,py,pz)=(pc(0,sq%nx).abs(),pc(1,(sq/nx)%ny),pc(2,sq/nx/ny)); if px<10.&&(py-yn).abs()<10.&&pz<tip-0.2&&(vw[0]!=0.||vw[1]!=0.){let b=c/L; if cb[b]==u32::MAX{cb[b]=(co.len()/(19*L)) as u32;co.resize(co.len()+19*L,0f32);} co[cb[b] as usize*19*L+l*L+c%L]=6.*W[l]*(C[l][0] as f32*vw[0]+C[l][1] as f32*vw[1]);}}
   ix[(c/L*19+l)*L+c%L]=(if typ[sq]==1{O[l]*na+me}else{sl*na+no[sq] as usize}) as u32;}}
 let nbs:Vec<(u32,u8)>=bd.iter().map(|&q|{let q=q as usize; let(i,j,k)=(q%nx,(q/nx)%ny,q/nx/ny); let ii=if i==0{1}else if i==nx-1{i-1}else{i}; let jj=if j==0{1}else if j==ny-1{j-1}else{j}; let kk=if k==0{1}else if k==nz-1{k-1}else if typ[q]==2&&i>0&&i<nx-1&&j>0&&j<ny-1{k-1}else{k}; let b=id(ii,jj,kk); let wi=typ[q]==2&&((i==0&&vw[0]>0.)||(i==nx-1&&vw[0]<0.)||(j==0&&vw[1]>0.)||(j==ny-1&&vw[1]<0.)); (if typ[b]==1{u32::MAX}else{no[b]},if wi{5}else{typ[q]})}).collect();
 let mut fa=vec![0f32;19*na]; for i in 0..19{for q in 0..na{fa[i*na+q]=W[i]}} let mut fb=fa.clone();
 let mut mm=vec![0f32;4*na]; for q in 0..na{mm[q]=1.} let mut mq=vec![0f32;5*na]; let mut cnt=0f32;
 let t0=std::time::Instant::now(); let mut log=std::fs::File::create(format!("{}.log",a[6])).unwrap();
 for st in 0..set+avg{ let ac=st>=set&&st%10==0; if ac{cnt+=1.} let ramp=((st as f32)/1500.).min(1.); let(pa,pb,pm,pg)=(P(fa.as_mut_ptr()),P(fb.as_mut_ptr()),P(mm.as_mut_ptr()),P(mq.as_mut_ptr())); let ix=&ix; let cb=&cb; let co=&co; let nb_=nf2/L;
  let at=std::sync::atomic::AtomicUsize::new(0); let at=&at; std::thread::scope(|sc|{for _ in 0..nt{sc.spawn(move||unsafe{let(pa,pb,pm,pg)=(pa,pb,pm,pg);
   loop{let b0=at.fetch_add(512,std::sync::atomic::Ordering::Relaxed); if b0>=nb_{break} for b in b0..(b0+512).min(nb_){ let mut f=[[0f32;L];19]; let t=&ix[b*19*L..(b+1)*19*L]; for l in 0..19{for v in 0..L{f[l][v]=pa.g(*t.get_unchecked(l*L+v) as usize)}}
    if cb[b]!=u32::MAX{let o=cb[b] as usize*19*L; for l in 0..19{for v in 0..L{f[l][v]+=ramp*co[o+l*L+v]}}}
    let mut r=[0f32;L];let mut u=[[0f32;L];3]; for l in 0..19{for v in 0..L{r[v]+=f[l][v]} for d in 0..3{if C[l][d]!=0{let c=C[l][d] as f32; for v in 0..L{u[d][v]+=c*f[l][v]}}}}
    let mut uu=[0f32;L]; for d in 0..3{for v in 0..L{u[d][v]/=r[v]; uu[v]+=u[d][v]*u[d][v]}}
    let mut p=[[0f32;L];6]; // Pi_neq = Summe f cc - rho uu - rho/3
    for l in 1..19{let c=[C[l][0] as f32,C[l][1] as f32,C[l][2] as f32]; let g=[c[0]*c[0],c[1]*c[1],c[2]*c[2],c[0]*c[1],c[0]*c[2],c[1]*c[2]]; for d in 0..6{if g[d]!=0.{for v in 0..L{p[d][v]+=g[d]*f[l][v]}}}}
    for v in 0..L{let t=r[v]/3.; p[0][v]-=t+r[v]*u[0][v]*u[0][v];p[1][v]-=t+r[v]*u[1][v]*u[1][v];p[2][v]-=t+r[v]*u[2][v]*u[2][v];p[3][v]-=r[v]*u[0][v]*u[1][v];p[4][v]-=r[v]*u[0][v]*u[2][v];p[5][v]-=r[v]*u[1][v]*u[2][v];}
    let mut w=[0f32;L];let mut tr=[0f32;L]; for v in 0..L{let pq=(p[0][v]*p[0][v]+p[1][v]*p[1][v]+p[2][v]*p[2][v]+2.*(p[3][v]*p[3][v]+p[4][v]*p[4][v]+p[5][v]*p[5][v])).sqrt(); let tau=0.5*(tau0+(tau0*tau0+18.*1.41421*0.03*pq/r[v]).sqrt()); w[v]=1.-1./tau; tr[v]=(p[0][v]+p[1][v]+p[2][v])/3.;}
    for l in 0..19{let c=[C[l][0] as f32,C[l][1] as f32,C[l][2] as f32]; let o=l*na+b*L; for v in 0..L{let cu=c[0]*u[0][v]+c[1]*u[1][v]+c[2]*u[2][v]; let e=W[l]*r[v]*(1.+3.*cu+4.5*cu*cu-1.5*uu[v]); let h=c[0]*c[0]*p[0][v]+c[1]*c[1]*p[1][v]+c[2]*c[2]*p[2][v]+2.*(c[0]*c[1]*p[3][v]+c[0]*c[2]*p[4][v]+c[1]*c[2]*p[5][v])-tr[v]; pb.s(o+v,e+w[v]*W[l]*4.5*h)}}
    for v in 0..L{let q=b*L+v; pm.s(q,r[v]); for d in 0..3{pm.s((d+1)*na+q,u[d][v])}} if ac{for v in 0..L{let q=b*L+v; pg.s(q,pg.g(q)+r[v]); for d in 0..3{pg.s((d+1)*na+q,pg.g((d+1)*na+q)+u[d][v])} pg.s(4*na+q,pg.g(4*na+q)+uu[v].sqrt())}}
   }}});}});
  for(c,&(b,ty)) in nbs.iter().enumerate(){let q=nf2+c; let b=b as usize; let(r,u)=if ty==3{(mm[b],[0.,0.,uin*ramp])}else if ty==5{(1.,[vw[0]*ramp,vw[1]*ramp,0.])}else if b==u32::MAX as usize||b>=nf2{(1.,[0.;3])}else{(1.,[mm[na+b].clamp(-0.2,0.2),mm[2*na+b].clamp(-0.2,0.2),mm[3*na+b].clamp(-0.2,0.2)])}; let uu=u[0]*u[0]+u[1]*u[1]+u[2]*u[2]; for l in 0..19{fb[l*na+q]=feq(l,r,u,uu)} mm[q]=r;for d in 0..3{mm[(d+1)*na+q]=u[d]} if ac{mq[q]+=r;for d in 0..3{mq[(d+1)*na+q]+=u[d]} mq[4*na+q]+=uu.sqrt()}}
  std::mem::swap(&mut fa,&mut fb);
  if st%250==249{ let mut m=vec![0f32;4*nn]; for q in 0..nn{if no[q]!=u32::MAX{for d in 0..4{m[d*nn+q]=mm[d*na+no[q] as usize]}}} let k=nz-3; let mut p=0.;let mut c=0.; let j=((yh-0.5-lo[1])/dx) as usize; let mut qs=0.; for y in 0..ny{for x in 0..nx{let q=id(x,y,k); let(xx,yy)=(pc(0,x),pc(1,y)); if xx.abs()>18.&&xx.abs()<25.&&xx<25.&&yy> -48.&&yy< -22.&&typ[q]==0{p+=(m[q]-1.) as f64;c+=1.}}} for z in 0..nz{for x in 0..nx{let q=id(x,j,z); if pc(0,x).abs()<10.2&&pc(2,z)< -28.6&&pc(2,z)> -33.&&typ[q]==0{qs+=m[2*nn+q] as f64}}}
   let mxu=(0..nn).map(|q|m[nn+q].powi(2)+m[2*nn+q].powi(2)+m[3*nn+q].powi(2)).fold(0f32,f32::max).sqrt(); if !(p.is_finite()){eprintln!("NaN");std::process::exit(3)} writeln!(log,"{} dp {:.2} Pa  Schlitz {:.4} l/s umax {:.1} m/s  {:.0}s",st+1,p/c/3.*1.05/(us as f64).powi(2),qs/us as f64*dx*dx*1e-3,mxu/us,t0.elapsed().as_secs_f32()).unwrap();}
 }
 let mut mean=vec![0f32;5*nn]; for q in 0..nn{if no[q]!=u32::MAX{for d in 0..5{mean[d*nn+q]=mq[d*na+no[q] as usize]}}}
 for v in mean.iter_mut(){*v/=cnt} for v in mean[nn..].iter_mut(){*v/=us}
 let by:Vec<u8>=mean.iter().flat_map(|v|v.to_le_bytes()).collect(); std::fs::write(format!("{}.f32",a[6]),by).unwrap(); println!("{} {} {}",nx,ny,nz);
}
