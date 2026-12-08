// converted from add7_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 ;
  output po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 ;
  wire n24 , n25 , n26 , n27 , n28 , n29 , n30 , n31 , n32 , n33 , n34 , n35 ,
    n36 , n37 , n38 , n39 , n40 , n41 , n42 , n43 , n44 , n45 , n46 , n47 ,
    n48 , n49 , n50 , n51 , n52 , n53 , n54 , n55 , n56 , n57 , n58 , n59 ,
    n60 , n61 , n62 , n63 , n64 , n65 , n66 , n67 , n68 , n69 , n70 , n71 ,
    n72 , n73 , n74 , n75 , n76 , n77 , n23 , n78 , n17 , n79 , n18 , n80 ,
    n19 , n81 , n20 , n82 , n21 , n83 , n22 , n84 , n16 ;
  assign n24 = ~n2 ;
  assign n25 = ~n9 ;
  assign n26 = n8 & n15 ;
  assign n27 = ~n26 ;
  assign n28 = n7 & n14 ;
  assign n29 = ~n28 ;
  assign n30 = n6 & n13 ;
  assign n31 = ~n30 ;
  assign n32 = n6 | n13 ;
  assign n33 = ~n32 ;
  assign n34 = n31 & n32 ;
  assign n35 = n30 | n33 ;
  assign n36 = n5 & n12 ;
  assign n37 = ~n36 ;
  assign n38 = n4 & n11 ;
  assign n39 = ~n38 ;
  assign n40 = n4 | n11 ;
  assign n41 = ~n40 ;
  assign n42 = n39 & n40 ;
  assign n43 = n38 | n41 ;
  assign n44 = n3 & n10 ;
  assign n45 = ~n44 ;
  assign n46 = n2 & n9 ;
  assign n47 = n24 | n25 ;
  assign n48 = n3 | n10 ;
  assign n49 = ~n48 ;
  assign n50 = n45 & n48 ;
  assign n51 = n44 | n49 ;
  assign n52 = n47 | n51 ;
  assign n53 = ( n3 & n10 ) | ( n3 & n46 ) | ( n10 & n46 ) ;
  assign n54 = ~n53 ;
  assign n55 = n43 | n54 ;
  assign n56 = ( n4 & n11 ) | ( n4 & n53 ) | ( n11 & n53 ) ;
  assign n57 = ~n56 ;
  assign n58 = n5 | n12 ;
  assign n59 = ~n58 ;
  assign n60 = n37 & n58 ;
  assign n61 = n36 | n59 ;
  assign n62 = n57 | n61 ;
  assign n63 = ( n5 & n12 ) | ( n5 & n56 ) | ( n12 & n56 ) ;
  assign n64 = ~n63 ;
  assign n65 = n35 | n64 ;
  assign n66 = ( n6 & n13 ) | ( n6 & n63 ) | ( n13 & n63 ) ;
  assign n67 = ~n66 ;
  assign n68 = n7 | n14 ;
  assign n69 = ~n68 ;
  assign n70 = n29 & n68 ;
  assign n71 = n28 | n69 ;
  assign n72 = n67 | n71 ;
  assign n73 = ( n7 & n14 ) | ( n7 & n66 ) | ( n14 & n66 ) ;
  assign n74 = n8 | n15 ;
  assign n75 = n27 & n74 ;
  assign n76 = n73 & n75 ;
  assign n77 = ~n76 ;
  assign n23 = ( n8 & n15 ) | ( n8 & n73 ) | ( n15 & n73 ) ;
  assign n78 = n46 | n50 ;
  assign n17 = n52 & n78 ;
  assign n79 = n42 | n53 ;
  assign n18 = n55 & n79 ;
  assign n80 = n56 | n60 ;
  assign n19 = n62 & n80 ;
  assign n81 = n34 | n63 ;
  assign n20 = n65 & n81 ;
  assign n82 = n66 | n70 ;
  assign n21 = n72 & n82 ;
  assign n83 = n73 | n75 ;
  assign n22 = n77 & n83 ;
  assign n84 = n2 | n9 ;
  assign n16 = n47 & n84 ;
  assign po0 = n16 ;
  assign po1 = n17 ;
  assign po2 = n18 ;
  assign po3 = n19 ;
  assign po4 = n20 ;
  assign po5 = n21 ;
  assign po6 = n22 ;
  assign po7 = n23 ;
endmodule
