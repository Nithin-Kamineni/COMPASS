// converted from add2_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , po0 , po1 , po2 ) ;
  input n2 , n3 , n4 , n5 ;
  output po0 , po1 , po2 ;
  wire n9 , n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 , n18 , n19 , n8 ,
    n20 , n7 , n21 , n6 ;
  assign n9 = ~n2 ;
  assign n10 = ~n4 ;
  assign n11 = n3 & n5 ;
  assign n12 = ~n11 ;
  assign n13 = n2 & n4 ;
  assign n14 = n9 | n10 ;
  assign n15 = n3 | n5 ;
  assign n16 = ~n15 ;
  assign n17 = n12 & n15 ;
  assign n18 = n11 | n16 ;
  assign n19 = n14 | n18 ;
  assign n8 = ( n3 & n5 ) | ( n3 & n13 ) | ( n5 & n13 ) ;
  assign n20 = n13 | n17 ;
  assign n7 = n19 & n20 ;
  assign n21 = n2 | n4 ;
  assign n6 = n14 & n21 ;
  assign po0 = n6 ;
  assign po1 = n7 ;
  assign po2 = n8 ;
endmodule
