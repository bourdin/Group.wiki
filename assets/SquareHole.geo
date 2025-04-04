SetFactory("OpenCASCADE");
W = 5;
H = 5;
R = 1.5;
h = .01;

Rectangle(1) = {-W/2,-H/2,0,W,H};
Disk(10) = {0.,0.,0.,R,R};
BooleanDifference{Surface{1}; Delete; }{Surface{10}; Delete;}

Field[1] = MathEval;
Field[1].F = "0.25";
Background Field = 1;

Physical Surface(100) = {1};
Physical Line (20) = {7};
Physical Line (30) = {8};
Physical Line (40) = {6};
Physical Line (50) = {9};