// converted from adder_4bit by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , po0 , po1 , po2 ,
    po3 , po4 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 ;
  output po0 , po1 , po2 , po3 , po4 ;
  wire n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 , n26 , n27 ,
    n28 , n29 , n30 , n31 , t0 , n32 , n33 , n34 , t1 , n35 , n36 , t2 ,
    n37 , t3 , n38 , n15 , n39 , n40 , n11 , n41 , t4 , n42 , n12 , n43 ,
    t5 , n44 , n13 , n45 , t6 , n46 , n47 , t7 , n48 , n14 ;
  assign n16 = ~n10 & ~n6 ;
  assign n17 = ~n6 ;
  assign n18 = ~n10 ;
  assign n19 = ~n18 & ~n17 ;
  assign n20 = ~n5 ;
  assign n21 = ~n9 ;
  assign n22 = ~n21 & ~n20 ;
  assign n23 = ~n9 & ~n5 ;
  assign n24 = ~n4 ;
  assign n25 = ~n8 ;
  assign n26 = ~n25 & ~n24 ;
  assign n27 = ~n3 ;
  assign n28 = ~n7 ;
  assign n29 = ~n28 & ~n27 ;
  assign n30 = ~n2 ;
  assign n31 = ~n7 & ~n3 ;
  assign t0 = ~n31 & ~n29 ;
  assign n32 = t0 & ~n30 ;
  assign n33 = ~n32 & ~n29 ;
  assign n34 = ~n8 & ~n4 ;
  assign t1 = ~n34 & ~n33 ;
  assign n35 = t1 & ~n26 ;
  assign n36 = ~n35 & ~n26 ;
  assign t2 = ~n36 & ~n23 ;
  assign n37 = t2 & ~n22 ;
  assign t3 = ~n37 & ~n22 ;
  assign n38 = t3 & ~n19 ;
  assign n15 = ~n38 & ~n16 ;
  assign n39 = ~n31 & ~n29 ;
  assign n40 = ~n39 & ~n2 ;
  assign n11 = ~n40 & ~n32 ;
  assign n41 = ~n34 & ~n26 ;
  assign t4 = ~n41 & ~n32 ;
  assign n42 = t4 & ~n29 ;
  assign n12 = ~n42 & ~n35 ;
  assign n43 = ~n23 & ~n22 ;
  assign t5 = ~n35 & ~n26 ;
  assign n44 = t5 & ~n43 ;
  assign n13 = ~n44 & ~n37 ;
  assign n45 = ~n16 & ~n19 ;
  assign t6 = ~n45 & ~n37 ;
  assign n46 = t6 & ~n22 ;
  assign n47 = ~n37 & ~n22 ;
  assign t7 = ~n47 & ~n16 ;
  assign n48 = t7 & ~n19 ;
  assign n14 = ~n48 & ~n46 ;
  assign po0 = n11 ;
  assign po1 = n12 ;
  assign po2 = n13 ;
  assign po3 = n14 ;
  assign po4 = n15 ;
endmodule
