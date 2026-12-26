# Frontluefter-Fall: flu.py NAME COWL MOUNT HOT [Zusatzteil.brep ...]
import cadquery as cq,sys,os,shutil,re
ZF=float(os.environ.get('ZF','-.5')); V=cq.Vector; n,cf,mf,hf=sys.argv[1:5]; EX=sys.argv[5:]; L=lambda f:cq.Shape.importBrep(f); D='/tmp/cfd/'+n
shutil.rmtree(D,ignore_errors=True)
for k in('0','constant/triSurface','system'): os.makedirs(D+'/'+k)
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0)); cy=lambda r,y0,y1,z=ZF:cq.Solid.makeCylinder(r,y1-y0,V(0,y0,z),V(0,1,0))
H=L(hf).Solids(); ks=max(H,key=lambda s:s.BoundingBox().xlen); kern=[s for s in H if s is not ks][0]; ZH=-14.
lu=bx(-15,15,-54.2,-44.2,ZF-15,ZF+15).cut(cy(14,-55,-44)).fuse(cy(8.4,-54.2,-44.2))
for a in(0,120,240): lu=lu.fuse(bx(7,14.5,-46.2,-44.2,ZF-.7,ZF+.7).rotate(V(0,0,ZF),V(0,1,ZF),a+30))
S={'cowl':L(cf),'ks':ks,'hb':kern.intersect(bx(-30,30,-60,0,ZH,30)),'hz':kern.intersect(bx(-30,30,-60,0,-60,ZH)),'mount':L(mf),'eddy':L('eddy2.brep'),'back':L('backeddy2.brep'),'luft':lu}
for i,e in enumerate(EX): S['ex%d'%i]=L(e)
def stl(k,s):
    v,t=s.tessellate(.02,.2)
    with open(D+'/constant/triSurface/%s.stl'%k,'w') as f:
        f.write('solid %s\n'%k)
        for a,b,c in t:
            P=[v[i] for i in(a,b,c)]; N=(P[1]-P[0]).cross(P[2]-P[0]); l=N.Length
            if l<1e-12: continue
            N=N/l; f.write('facet normal %g %g %g\nouter loop\n'%(N.x,N.y,N.z)+''.join('vertex %.8g %.8g %.8g\n'%(p.x*1e-3,p.y*1e-3,p.z*1e-3) for p in P)+'endloop\nendfacet\n')
        f.write('endsolid %s\n'%k)
for k,s in S.items(): stl(k,s)
FF=lambda c,o:'FoamFile{version 2.0;format ascii;class %s;object %s;}\n'%(c,o)
W=lambda p,c,b:open(D+'/'+p,'w').write(FF(c,p.split('/')[-1])+(b if 'fv' in p or p[0]=='0' else re.sub(r'([A-Za-z])\(',r'\1 (',b)))
W('system/blockMeshDict','dictionary','''convertToMeters 0.001;
vertices((-34 -76 -48)(34 -76 -48)(34 4 -48)(-34 4 -48)(-34 -76 18)(34 -76 18)(34 4 18)(-34 4 18));
blocks(hex(0 1 2 3 4 5 6 7)(34 40 33) simpleGrading(1 1 1)); edges();
boundary(aussen{type patch;faces((0 4 7 3)(0 3 2 1)(1 2 6 5)(0 1 5 4)(3 7 6 2)(4 5 6 7));}); mergePatchPairs();''')
W('system/surfaceFeatureExtractDict','dictionary',''.join('%s.stl{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{includedAngle 150;}writeObj no;}\n'%k for k in S))
lv={'ks':'(3 3)','hb':'(3 3)','hz':'(1 2)','luft':'(2 2)','mount':'(1 2)','cowl':'(1 2)'}
W('system/snappyHexMeshDict','dictionary','castellatedMesh true;snap true;addLayers false;geometry{'+''.join('%s.stl{type triSurfaceMesh;name %s;}\n'%(k,k) for k in S)+'''
 kk{type searchableBox;min(-0.0165 -0.0452 -0.0145);max(0.0165 -0.0275 0.0062);} um{type searchableBox;min(-0.0165 -0.0545 -0.0200);max(0.0165 -0.0220 0.0140);} }
castellatedMeshControls{maxLocalCells 3000000;maxGlobalCells 4000000;minRefinementCells 10;nCellsBetweenLevels 2;maxLoadUnbalance 0.1;
features('''+''.join('{file "%s.eMesh";level %d;}'%(k,3 if k in('ks','hb') else 1) for k in S)+''');
refinementSurfaces{'''+''.join('%s{level %s;patchInfo{type wall;}}'%(k,lv.get(k,'(1 2)')) for k in S)+'''}
resolveFeatureAngle 30;refinementRegions{kk{mode inside;levels((1 3));}um{mode inside;levels((1 2));}} locationInMesh(0.0331 -0.0721 -0.0401);allowFreeStandingZoneFaces true;}
snapControls{nSmoothPatch 3;tolerance 2;nSolveIter 25;nRelaxIter 5;nFeatureSnapIter 6;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}
addLayersControls{relativeSizes true;layers{}expansionRatio 1;finalLayerThickness 0.3;minThickness 0.1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}
meshQualityControls{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality -1e30;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}
mergeTolerance 1e-6;''')
W('system/topoSetDict','dictionary','actions({name fc;type cellSet;action new;source cylinderAnnulusToCell;p1 (0 -0.0525 %g);p2 (0 -0.0465 %g);outerRadius 0.0140;innerRadius 0.0084;}{name fan;type cellZoneSet;action new;source setToCellZone;set fc;});'%(ZF*1e-3,ZF*1e-3))
W('system/decomposeParDict','dictionary','numberOfSubdomains 4;method simple;simpleCoeffs{n(2 2 1);delta 0.001;}')
W('system/controlDict','dictionary','application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime 200;deltaT 1;writeControl timeStep;writeInterval 200;purgeWrite 1;writeFormat binary;writePrecision 7;timeFormat general;runTimeModifiable false;')
W('system/fvSchemes','dictionary','ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,T) bounded Gauss linearUpwind grad(T);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;}laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}')
W('system/fvSolution','dictionary','solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-7;relTol 0.05;}T{solver PBiCGStab;preconditioner DILU;tolerance 1e-10;relTol 1e-4;maxIter 2000;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-8;relTol 0.1;}}SIMPLE{nNonOrthogonalCorrectors 0;consistent yes;}relaxationFactors{equations{U 0.8;k 0.6;omega 0.6;T 0.999;}}')
W('constant/transportProperties','dictionary','transportModel Newtonian;nu 1.6e-5;DT DT [0 2 -1 0 0 0 0] 2.25e-5;')
W('constant/turbulenceProperties','dictionary','simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}')
P0,QM,Ln=35.,2.17e-3,.006; A=3.1416*(.014**2-.0084**2); s=P0/1.2/Ln
W('constant/fvOptions','dictionary','fan{type vectorSemiImplicitSource;active true;vectorSemiImplicitSourceCoeffs{selectionMode cellZone;cellZone fan;volumeMode specific;injectionRateSuSp{U ((0 %g 0) %g);}}}'%(s,-s/(QM/A)))
wl='"(%s)"'%'|'.join(S)
F=lambda nm,dim,i,cls,b:W('0/'+nm,cls,'dimensions %s;internalField uniform %s;boundaryField{"proc.*"{type processor;value $internalField;}%s}'%(dim,i,b))
F('U','[0 1 -1 0 0 0 0]','(0 0 0)','volVectorField','aussen{type pressureInletOutletVelocity;value uniform (0 0 0);}%s{type noSlip;}'%wl)
F('p','[0 2 -2 0 0 0 0]','0','volScalarField','aussen{type totalPressure;p0 uniform 0;}%s{type zeroGradient;}'%wl)
F('k','[0 2 -2 0 0 0 0]','0.05','volScalarField','aussen{type inletOutlet;inletValue uniform 1e-4;value uniform 1e-4;}%s{type kqRWallFunction;value uniform 1e-3;}'%wl)
F('omega','[0 0 -1 0 0 0 0]','2000','volScalarField','aussen{type inletOutlet;inletValue uniform 100;value uniform 100;}%s{type omegaWallFunction;value uniform 2000;}'%wl)
F('nut','[0 2 -1 0 0 0 0]','0','volScalarField','aussen{type calculated;value uniform 0;}%s{type nutUSpaldingWallFunction;value uniform 0;}'%wl)
F('T','[0 0 0 1 0 0 0]','0','volScalarField','aussen{type inletOutlet;inletValue uniform 0;value uniform 0;}%s{type zeroGradient;}"(ks|hb)"{type fixedValue;value uniform 1;}'%wl)
print(n,'fertig aufgesetzt')
