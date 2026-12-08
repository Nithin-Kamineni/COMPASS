// converted from add3_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , po0 , po1 , po2 , po3 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 ;
  output po0 , po1 , po2 , po3 ;
  wire n12 , n13 , n14 , n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 ,
    n24 , n25 , n26 , n27 , n28 , n29 , n30 , n31 , n11 , n32 , n9 , n33 ,
    n10 , n34 , n8 ;
  assign n12 = ~n2 ;
  assign n13 = ~n5 ;
  assign n14 = n4 & n7 ;
  assign n15 = ~n14 ;
  assign n16 = n3 & n6 ;
  assign n17 = ~n16 ;
  assign n18 = n2 & n5 ;
  assign n19 = n12 | n13 ;
  assign n20 = n3 | n6 ;
  assign n21 = ~n20 ;
  assign n22 = n17 & n20 ;
  assign n23 = n16 | n21 ;
  assign n24 = n19 | n23 ;
  assign n25 = ( n3 & n6 ) | ( n3 & n18 ) | ( n6 & n18 ) ;
  assign n26 = ~n25 ;
  assign n27 = n4 | n7 ;
  assign n28 = ~n27 ;
  assign n29 = n15 & n27 ;
  assign n30 = n14 | n28 ;
  assign n31 = n26 | n30 ;
  assign n11 = ( n4 & n7 ) | ( n4 & n25 ) | ( n7 & n25 ) ;
  assign n32 = n18 | n22 ;
  assign n9 = n24 & n32 ;
  assign n33 = n25 | n29 ;
  assign n10 = n31 & n33 ;
  assign n34 = n2 | n5 ;
  assign n8 = n19 & n34 ;
  assign po0 = n8 ;
  assign po1 = n9 ;
  assign po2 = n10 ;
  assign po3 = n11 ;
endmodule
