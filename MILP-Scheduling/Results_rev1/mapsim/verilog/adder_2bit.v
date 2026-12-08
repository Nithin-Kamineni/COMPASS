// converted from adder_2bit by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , po0 , po1 , po2 ) ;
  input n2 , n3 , n4 , n5 , n6 ;
  output po0 , po1 , po2 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 , t0 , n18 , n19 , n20 ,
    t1 , n21 , n22 , n9 , n23 , n24 , n7 , n25 , t2 , n26 , n8 ;
  assign n10 = ~n4 ;
  assign n11 = ~n6 ;
  assign n12 = ~n11 & ~n10 ;
  assign n13 = ~n3 ;
  assign n14 = ~n5 ;
  assign n15 = ~n14 & ~n13 ;
  assign n16 = ~n2 ;
  assign n17 = ~n5 & ~n3 ;
  assign t0 = ~n17 & ~n15 ;
  assign n18 = t0 & ~n16 ;
  assign n19 = ~n18 & ~n15 ;
  assign n20 = ~n6 & ~n4 ;
  assign t1 = ~n20 & ~n19 ;
  assign n21 = t1 & ~n12 ;
  assign n22 = ~n21 & ~n12 ;
  assign n9 = ~n22 ;
  assign n23 = ~n17 & ~n15 ;
  assign n24 = ~n23 & ~n2 ;
  assign n7 = ~n24 & ~n18 ;
  assign n25 = ~n20 & ~n12 ;
  assign t2 = ~n25 & ~n18 ;
  assign n26 = t2 & ~n15 ;
  assign n8 = ~n26 & ~n21 ;
  assign po0 = n7 ;
  assign po1 = n8 ;
  assign po2 = n9 ;
endmodule
