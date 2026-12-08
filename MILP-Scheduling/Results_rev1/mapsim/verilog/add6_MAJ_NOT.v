// converted from add6_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    po0 , po1 , po2 , po3 , po4 , po5 , po6 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ;
  output po0 , po1 , po2 , po3 , po4 , po5 , po6 ;
  wire n21 , n22 , n23 , n24 , n25 , n26 , n27 , n28 , n29 , n30 , n31 , n32 ,
    n33 , n34 , n35 , n36 , n37 , n38 , n39 , n40 , n41 , n42 , n43 , n44 ,
    n45 , n46 , n47 , n48 , n49 , n50 , n51 , n52 , n53 , n54 , n55 , n56 ,
    n57 , n58 , n59 , n60 , n61 , n62 , n63 , n64 , n65 , n66 , n67 , n20 ,
    n68 , n15 , n69 , n16 , n70 , n17 , n71 , n18 , n72 , n19 , n73 , n14 ;
  assign n21 = ~n2 ;
  assign n22 = ~n8 ;
  assign n23 = n7 & n13 ;
  assign n24 = ~n23 ;
  assign n25 = n6 & n12 ;
  assign n26 = ~n25 ;
  assign n27 = n6 | n12 ;
  assign n28 = ~n27 ;
  assign n29 = n26 & n27 ;
  assign n30 = n25 | n28 ;
  assign n31 = n5 & n11 ;
  assign n32 = ~n31 ;
  assign n33 = n4 & n10 ;
  assign n34 = ~n33 ;
  assign n35 = n4 | n10 ;
  assign n36 = ~n35 ;
  assign n37 = n34 & n35 ;
  assign n38 = n33 | n36 ;
  assign n39 = n3 & n9 ;
  assign n40 = ~n39 ;
  assign n41 = n2 & n8 ;
  assign n42 = n21 | n22 ;
  assign n43 = n3 | n9 ;
  assign n44 = ~n43 ;
  assign n45 = n40 & n43 ;
  assign n46 = n39 | n44 ;
  assign n47 = n42 | n46 ;
  assign n48 = ( n3 & n9 ) | ( n3 & n41 ) | ( n9 & n41 ) ;
  assign n49 = ~n48 ;
  assign n50 = n38 | n49 ;
  assign n51 = ( n4 & n10 ) | ( n4 & n48 ) | ( n10 & n48 ) ;
  assign n52 = ~n51 ;
  assign n53 = n5 | n11 ;
  assign n54 = ~n53 ;
  assign n55 = n32 & n53 ;
  assign n56 = n31 | n54 ;
  assign n57 = n52 | n56 ;
  assign n58 = ( n5 & n11 ) | ( n5 & n51 ) | ( n11 & n51 ) ;
  assign n59 = ~n58 ;
  assign n60 = n30 | n59 ;
  assign n61 = ( n6 & n12 ) | ( n6 & n58 ) | ( n12 & n58 ) ;
  assign n62 = ~n61 ;
  assign n63 = n7 | n13 ;
  assign n64 = ~n63 ;
  assign n65 = n24 & n63 ;
  assign n66 = n23 | n64 ;
  assign n67 = n62 | n66 ;
  assign n20 = ( n7 & n13 ) | ( n7 & n61 ) | ( n13 & n61 ) ;
  assign n68 = n41 | n45 ;
  assign n15 = n47 & n68 ;
  assign n69 = n37 | n48 ;
  assign n16 = n50 & n69 ;
  assign n70 = n51 | n55 ;
  assign n17 = n57 & n70 ;
  assign n71 = n29 | n58 ;
  assign n18 = n60 & n71 ;
  assign n72 = n61 | n65 ;
  assign n19 = n67 & n72 ;
  assign n73 = n2 | n8 ;
  assign n14 = n42 & n73 ;
  assign po0 = n14 ;
  assign po1 = n15 ;
  assign po2 = n16 ;
  assign po3 = n17 ;
  assign po4 = n18 ;
  assign po5 = n19 ;
  assign po6 = n20 ;
endmodule
