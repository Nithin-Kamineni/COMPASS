// converted from add4_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , po0 , po1 , po2 , po3 ,
    po4 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 ;
  output po0 , po1 , po2 , po3 , po4 ;
  wire n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 , n26 ,
    n27 , n28 , n29 , n30 , n31 , n32 , n33 , n34 , n35 , n36 , n37 , n38 ,
    n39 , n40 , n41 , n42 , n43 , n14 , n44 , n11 , n45 , n12 , n46 , n13 ,
    n47 , n10 ;
  assign n15 = ~n2 ;
  assign n16 = ~n6 ;
  assign n17 = n5 & n9 ;
  assign n18 = ~n17 ;
  assign n19 = n4 & n8 ;
  assign n20 = ~n19 ;
  assign n21 = n4 | n8 ;
  assign n22 = ~n21 ;
  assign n23 = n20 & n21 ;
  assign n24 = n19 | n22 ;
  assign n25 = n3 & n7 ;
  assign n26 = ~n25 ;
  assign n27 = n2 & n6 ;
  assign n28 = n15 | n16 ;
  assign n29 = n3 | n7 ;
  assign n30 = ~n29 ;
  assign n31 = n26 & n29 ;
  assign n32 = n25 | n30 ;
  assign n33 = n28 | n32 ;
  assign n34 = ( n3 & n7 ) | ( n3 & n27 ) | ( n7 & n27 ) ;
  assign n35 = ~n34 ;
  assign n36 = n24 | n35 ;
  assign n37 = ( n4 & n8 ) | ( n4 & n34 ) | ( n8 & n34 ) ;
  assign n38 = ~n37 ;
  assign n39 = n5 | n9 ;
  assign n40 = ~n39 ;
  assign n41 = n18 & n39 ;
  assign n42 = n17 | n40 ;
  assign n43 = n38 | n42 ;
  assign n14 = ( n5 & n9 ) | ( n5 & n37 ) | ( n9 & n37 ) ;
  assign n44 = n27 | n31 ;
  assign n11 = n33 & n44 ;
  assign n45 = n23 | n34 ;
  assign n12 = n36 & n45 ;
  assign n46 = n37 | n41 ;
  assign n13 = n43 & n46 ;
  assign n47 = n2 | n6 ;
  assign n10 = n28 & n47 ;
  assign po0 = n10 ;
  assign po1 = n11 ;
  assign po2 = n12 ;
  assign po3 = n13 ;
  assign po4 = n14 ;
endmodule
