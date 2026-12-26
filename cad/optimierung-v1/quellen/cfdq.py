# Fall erzeugen: cfd.py NAME COWLBREP
import cadquery as cq,sys,os,math,shutil
from cadquery import Vector as V
n,cf=sys.argv[1:3]; L=lambda f:cq.Shape.importBrep(f); D='/tmp/cfd/'+n; Q=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
shutil.rmtree(D,ignore_errors=True)
for k in('0','constant/triSurface','system'): os.makedirs(D+'/'+k)
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
TIP=-35.2; PZ=TIP-.2; YN=-36.07
import os as _o; NZ=_o.environ.get('NETZ','3'); HI=_o.environ.get('DRUCK','')=='hinten'
clip=bx(-1,60,-100,40,-60,-8)
S={'cowl':L(cf),'hot':L('o_hotA.brep').intersect(bx(-60,60,-100,40,-60,22)),'eddy':L('eddy2.brep'),'back':L('backeddy2.brep').intersect(bx(-60,60,-100,40,-60,22)),
 'druck':bx(-20,0,YN-10,YN+10,PZ-19,PZ),'geblaese':bx(17.0,26.9,-55,-15.2,-20.95,18.9)}
def stl(name,s,f):
    v,t=s.tessellate(.02,.2); f.write('solid %s\n'%name)
    for a,b,c in t:
        P=[v[i] for i in(a,b,c)]; N=(P[1]-P[0]).cross(P[2]-P[0]); l=N.Length
        if l<1e-12: continue
        N=N/l; f.write('facet normal %g %g %g\nouter loop\n'%(N.x,N.y,N.z)+''.join('vertex %.8g %.8g %.8g\n'%(p.x*1e-3,p.y*1e-3,p.z*1e-3) for p in P)+'endloop\nendfacet\n')
    f.write('endsolid %s\n'%name)
for k,s in S.items():
    if k!='geblaese':
        with open(D+'/constant/triSurface/%s.stl'%k,'w') as f: stl(k,s,f)
    else:
        with open(D+'/constant/triSurface/geblaese.stl','w') as f:
            fs=s.Faces(); bot=min(fs,key=lambda q:q.Center().z); z=bot.Center().z
            r=lambda x0,x1,y0,y1:cq.Face.makeFromWires(cq.Wire.makePolygon([V(x0,y0,z),V(x0,y1,z),V(x1,y1,z),V(x1,y0,z)],close=True))
            inl=(17.7,25.4,-48.8,-21.2); rest=bot.cut(r(*inl))
            stl('wand',cq.Compound.makeCompound([q for q in fs if q is not bot]+list(rest.Faces())),f); stl('einlass',r(*inl),f); GEB=(cq.Compound.makeCompound([q for q in fs if q is not bot]+list(rest.Faces())),r(*inl))
with open(D+'/constant/triSurface/geblaese.stl','w') as f:
    stl('wand',cq.Compound.makeCompound(list(GEB[0].Faces())+list(GEB[0].mirror('YZ').Faces())),f); stl('einlass',cq.Compound.makeCompound([GEB[1],GEB[1].mirror('YZ')]),f)
A=(25.4-17.7)*(48.8-21.2)*1e-6; U=Q*1e-3/A
H=lambda c,o,l='':'FoamFile{version 2.0;format ascii;class %s;object %s;}\n'%(c,o)
import re
W=lambda p,c,o,b:open(D+'/'+p,'w').write(H(c,o)+(b if 'fv' in p or p[0]=='0' else re.sub(r'([A-Za-z])\(',r'\1 (',b)))
W('system/blockMeshDict','dictionary','blockMeshDict','''convertToMeters 0.001;
vertices((-46 -82 -54)(46 -82 -54)(46 10 -54)(-46 10 -54)(-46 -82 20)(46 -82 20)(46 10 20)(-46 10 20));
blocks(hex(0 1 2 3 4 5 6 7)(46 46 37) simpleGrading(1 1 1)); edges();
boundary(bett{type wall;faces((0 3 2 1));} aussen{type patch;faces((0 4 7 3)(1 2 6 5)(0 1 5 4)(3 7 6 2)(4 5 6 7));}); mergePatchPairs();''')
G=''.join('%s.stl{type triSurfaceMesh;name %s;}\n'%(k,k) for k in S)
W('system/surfaceFeatureExtractDict','dictionary','surfaceFeatureExtractDict',''.join('%s.stl{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{includedAngle 150;}writeObj no;}\n'%k for k in S))
lv={'cowl':'(1 2)','hot':'(1 2)','eddy':'(1 1)','back':'(1 1)','druck':'(2 2)'}
W('system/snappyHexMeshDict','dictionary','snappyHexMeshDict','castellatedMesh true;snap true;addLayers false;geometry{'+G+'''
 duese{type searchableBox;min(-0.016 -0.0435 -0.0380);max(0.016 -0.0245 -0.0300);} kanal{type searchableBox;min(0.0135 -0.0505 -0.0338);max(0.0275 -0.0195 -0.0205);} kanal2{type searchableBox;min(-0.0275 -0.0505 -0.0338);max(-0.0135 -0.0195 -0.0205);} }
castellatedMeshControls{maxLocalCells 3000000;maxGlobalCells 4000000;minRefinementCells 10;nCellsBetweenLevels 2;maxLoadUnbalance 0.1;
features('''+''.join('{file "%s.eMesh";level 2;}'%k for k in S)+''');
refinementSurfaces{'''+''.join('%s{level %s;patchInfo{type wall;}}'%(k,v) for k,v in lv.items())+'''geblaese{level (2 2);regions{wand{level (1 1);patchInfo{type wall;}}einlass{level (2 2);patchInfo{type patch;}}}}}
resolveFeatureAngle 30;refinementRegions{duese{mode inside;levels((1 '''+NZ+'''));}kanal{mode inside;levels((1 '''+NZ+'''));}kanal2{mode inside;levels((1 '''+NZ+'''));}} locationInMesh(0.0333 -0.0701 -0.0401);allowFreeStandingZoneFaces true;}
snapControls{nSmoothPatch 3;tolerance 2;nSolveIter 25;nRelaxIter 5;nFeatureSnapIter 6;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}
addLayersControls{relativeSizes true;layers{}expansionRatio 1;finalLayerThickness 0.3;minThickness 0.1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}
meshQualityControls{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality -1e30;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}
mergeTolerance 1e-6;''')
W('system/decomposeParDict','dictionary','decomposeParDict','numberOfSubdomains 4;method simple;simpleCoeffs{n(1 4 1);delta 0.001;}')
W('system/controlDict','dictionary','controlDict','''application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime 220;deltaT 1;writeControl timeStep;writeInterval 220;purgeWrite 1;writeFormat binary;writePrecision 7;timeFormat general;runTimeModifiable false;''')
W('system/fvSchemes','dictionary','fvSchemes','ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;}laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}')
W('system/fvSolution','dictionary','fvSolution','solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-7;relTol 0.05;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-8;relTol 0.1;}}SIMPLE{nNonOrthogonalCorrectors 0;consistent yes;}relaxationFactors{equations{U 0.8;k 0.6;omega 0.6;}}potentialFlow{nNonOrthogonalCorrectors 3;}')
W('constant/transportProperties','dictionary','transportProperties','transportModel Newtonian;nu 1.6e-5;')
W('constant/turbulenceProperties','dictionary','turbulenceProperties','simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}')
wl='"(cowl|hot|eddy|back|druck|bett|geblaese_wand)"'
F=lambda nm,dim,i,cls,b:W('0/'+nm,cls,nm,'dimensions %s;internalField uniform %s;boundaryField{"proc.*"{type processor;value $internalField;}%s}'%(dim,i,b))
F('U','[0 1 -1 0 0 0 0]','(0 0 0)','volVectorField','geblaese_einlass{type fixedValue;value uniform (0 0 %g);}aussen{type pressureInletOutletVelocity;value uniform (0 0 0);}%s{type noSlip;}'%(-U,wl))
F('p','[0 2 -2 0 0 0 0]','0','volScalarField','geblaese_einlass{type zeroGradient;}aussen{type totalPressure;p0 uniform 0;}%s{type zeroGradient;}'%wl)
k=1.5*(.08*U)**2; om=k**.5/(.09**.25*.6e-3)
F('k','[0 2 -2 0 0 0 0]','%g'%k,'volScalarField','geblaese_einlass{type fixedValue;value uniform %g;}aussen{type inletOutlet;inletValue uniform 1e-4;value uniform 1e-4;}%s{type kqRWallFunction;value uniform %g;}'%(k,wl,k))
F('omega','[0 0 -1 0 0 0 0]','%g'%om,'volScalarField','geblaese_einlass{type fixedValue;value uniform %g;}aussen{type inletOutlet;inletValue uniform 100;value uniform 100;}%s{type omegaWallFunction;value uniform %g;}'%(om,wl,om))
F('nut','[0 2 -1 0 0 0 0]','0','volScalarField','geblaese_einlass{type calculated;value uniform 0;}aussen{type calculated;value uniform 0;}%s{type nutUSpaldingWallFunction;value uniform 0;}'%wl)
print('U ein',round(U,2))
