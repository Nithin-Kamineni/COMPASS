// converted from adder_1bit by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , po0 , po1 ) ;
  input n2 , n3 , n4 ;
  output po0 , po1 ;
  wire n7 , n8 , n9 , n10 , n11 , t0 , n12 , n13 , n14 , n5 , n15 , n6 ;
  assign n7 = ~n3 ;
  assign n8 = ~n2 & ~n4 ;
  assign n9 = ~n4 ;
  assign n10 = ~n2 ;
  assign n11 = ~n10 & ~n9 ;
  assign t0 = ~n11 & ~n8 ;
  assign n12 = t0 & ~n7 ;
  assign n13 = ~n11 & ~n8 ;
  assign n14 = ~n13 & ~n3 ;
  assign n5 = ~n14 & ~n12 ;
  assign n15 = ~n12 & ~n11 ;
  assign n6 = ~n15 ;
  assign po0 = n5 ;
  assign po1 = n6 ;
endmodule
