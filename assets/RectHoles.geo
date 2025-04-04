SetFactory("OpenCASCADE");
W = 18;
H = 3;
R = 1;
h = .01;

Rectangle(1) = {-W/2,-H/2,0,W,H};
xc = {0.,3.,-3.,6.,-6.};
yc = {0.,0.,0., 0., 0.};
nc = #xc[];
For i In {0:nc-1}
    Disk(200+i) = {xc[i],yc[i],0,R};
    BooleanDifference{Surface{1}; Delete; }{Surface{200+i}; Delete;}
EndFor


Field[1] = MathEval;
Field[1].F = "0.25";
Background Field = 1;

Physical Surface (10) = {1};
Physical Line (20) = {33};
Physical Line (30) = {34};
Physical Line (40) = {32};
Physical Line (50) = {35};