SetFactory("OpenCASCADE");
W = 18;
H = 3;
D = 3;
R = 1;
h = .01;

Box(1) = {-W/2,-D/2,-H/2,W,D,H};
//xc = {0.,3.,-3.,6.,-6.};
//yc = {0.,0.,0., 0., 0.};
//nc = #xc[];
//For i In {0:nc-1}
//    Disk(200+i) = {xc[i],yc[i],0,R};
//    BooleanDifference{Surface{1}; Delete; }{Surface{200+i}; Delete;}
//EndFor


Field[1] = MathEval;
Field[1].F = "0.5";
Background Field = 1;

Physical Volume (10) = {1};
Physical Surface (20) = {1};
Physical Surface (30) = {2};
Physical Surface (40) = {3};
Physical Surface (50) = {4};