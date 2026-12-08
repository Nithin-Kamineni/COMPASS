// converted from add5_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , po0 , po1 ,
    po2 , po3 , po4 , po5 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 ;
  output po0 , po1 , po2 , po3 , po4 , po5 ;
  wire n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 , n26 , n27 , n28 , n29 ,
    n30 , n31 , n32 , n33 , n34 , n35 , n36 , n37 , n38 , n39 , n40 , n41 ,
    n42 , n43 , n44 , n45 , n46 , n47 , n48 , n49 , n50 , n51 , n52 , n53 ,
    n54 , n55 , n17 , n56 , n13 , n57 , n14 , n58 , n15 , n59 , n16 , n60 ,
    n12 ;
  assign n18 = ~n2 ;
  assign n19 = ~n7 ;
  assign n20 = n6 & n11 ;
  assign n21 = ~n20 ;
  assign n22 = n5 & n10 ;
  assign n23 = ~n22 ;
  assign n24 = n4 & n9 ;
  assign n25 = ~n24 ;
  assign n26 = n4 | n9 ;
  assign n27 = ~n26 ;
  assign n28 = n25 & n26 ;
  assign n29 = n24 | n27 ;
  assign n30 = n3 & n8 ;
  assign n31 = ~n30 ;
  assign n32 = n2 & n7 ;
  assign n33 = n18 | n19 ;
  assign n34 = n3 | n8 ;
  assign n35 = ~n34 ;
  assign n36 = n31 & n34 ;
  assign n37 = n30 | n35 ;
  assign n38 = n33 | n37 ;
  assign n39 = ( n3 & n8 ) | ( n3 & n32 ) | ( n8 & n32 ) ;
  assign n40 = ~n39 ;
  assign n41 = n29 | n40 ;
  assign n42 = ( n4 & n9 ) | ( n4 & n39 ) | ( n9 & n39 ) ;
  assign n43 = ~n42 ;
  assign n44 = n5 | n10 ;
  assign n45 = ~n44 ;
  assign n46 = n23 & n44 ;
  assign n47 = n22 | n45 ;
  assign n48 = n43 | n47 ;
  assign n49 = ( n5 & n10 ) | ( n5 & n42 ) | ( n10 & n42 ) ;
  assign n50 = ~n49 ;
  assign n51 = n6 | n11 ;
  assign n52 = ~n51 ;
  assign n53 = n21 & n51 ;
  assign n54 = n20 | n52 ;
  assign n55 = n50 | n54 ;
  assign n17 = ( n6 & n11 ) | ( n6 & n49 ) | ( n11 & n49 ) ;
  assign n56 = n32 | n36 ;
  assign n13 = n38 & n56 ;
  assign n57 = n28 | n39 ;
  assign n14 = n41 & n57 ;
  assign n58 = n42 | n46 ;
  assign n15 = n48 & n58 ;
  assign n59 = n49 | n53 ;
  assign n16 = n55 & n59 ;
  assign n60 = n2 | n7 ;
  assign n12 = n33 & n60 ;
  assign po0 = n12 ;
  assign po1 = n13 ;
  assign po2 = n14 ;
  assign po3 = n15 ;
  assign po4 = n16 ;
  assign po5 = n17 ;
endmodule
