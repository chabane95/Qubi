OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];

h q[2];
cu1(pi/2) q[1], q[2];
cu1(pi/8) q[0], q[2]; // Deliberate error. The correct angle is pi/4.
h q[1];
cu1(pi/2) q[0], q[1];
h q[0];
swap q[0], q[2];
