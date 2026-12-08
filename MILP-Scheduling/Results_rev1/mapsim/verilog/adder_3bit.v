// converted from adder_3bit by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , po0 , po1 , po2 , po3 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 ;
  output po0 , po1 , po2 , po3 ;
  wire n13 , n14 , n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , t0 ,
    n24 , n25 , n26 , t1 , n27 , n28 , n29 , t2 , n30 , n31 , n12 , n32 ,
    n33 , n9 , n34 , t3 , n35 , n10 , n36 , t4 , n37 , n11 ;
  assign n13 = ~n5 ;
  assign n14 = ~n8 ;
  assign n15 = ~n14 & ~n13 ;
  assign n16 = ~n4 ;
  assign n17 = ~n7 ;
  assign n18 = ~n17 & ~n16 ;
  assign n19 = ~n3 ;
  assign n20 = ~n6 ;
  assign n21 = ~n20 & ~n19 ;
  assign n22 = ~n2 ;
  assign n23 = ~n6 & ~n3 ;
  assign t0 = ~n23 & ~n21 ;
  assign n24 = t0 & ~n22 ;
  assign n25 = ~n24 & ~n21 ;
  assign n26 = ~n7 & ~n4 ;
  assign t1 = ~n26 & ~n25 ;
  assign n27 = t1 & ~n18 ;
  assign n28 = ~n27 & ~n18 ;
  assign n29 = ~n8 & ~n5 ;
  assign t2 = ~n29 & ~n28 ;
  assign n30 = t2 & ~n15 ;
  assign n31 = ~n30 & ~n15 ;
  assign n12 = ~n31 ;
  assign n32 = ~n23 & ~n21 ;
  assign n33 = ~n32 & ~n2 ;
  assign n9 = ~n33 & ~n24 ;
  assign n34 = ~n26 & ~n18 ;
  assign t3 = ~n34 & ~n24 ;
  assign n35 = t3 & ~n21 ;
  assign n10 = ~n35 & ~n27 ;
  assign n36 = ~n29 & ~n15 ;
  assign t4 = ~n36 & ~n27 ;
  assign n37 = t4 & ~n18 ;
  assign n11 = ~n37 & ~n30 ;
  assign po0 = n9 ;
  assign po1 = n10 ;
  assign po2 = n11 ;
  assign po3 = n12 ;
endmodule
