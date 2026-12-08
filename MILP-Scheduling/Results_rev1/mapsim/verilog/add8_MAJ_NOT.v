// converted from add8_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , n16 , n17 , po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 ,
    po8 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , n16 , n17 ;
  output po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 , po8 ;
  wire n27 , n28 , n29 , n30 , n31 , n32 , n33 , n34 , n35 , n36 , n37 , n38 ,
    n39 , n40 , n41 , n42 , n43 , n44 , n45 , n46 , n47 , n48 , n49 , n50 ,
    n51 , n52 , n53 , n54 , n55 , n56 , n57 , n58 , n59 , n60 , n61 , n62 ,
    n63 , n64 , n65 , n66 , n67 , n68 , n69 , n70 , n71 , n72 , n73 , n74 ,
    n75 , n76 , n77 , n78 , n79 , n80 , n81 , n82 , n83 , n84 , n85 , n86 ,
    n26 , n87 , n19 , n88 , n20 , n89 , n21 , n90 , n22 , n91 , n23 , n92 ,
    n24 , n93 , n94 , n95 , n96 , n25 , n97 , n18 ;
  assign n27 = ~n2 ;
  assign n28 = ~n10 ;
  assign n29 = n9 & n17 ;
  assign n30 = ~n29 ;
  assign n31 = n9 | n17 ;
  assign n32 = ~n31 ;
  assign n33 = n8 & n16 ;
  assign n34 = ~n33 ;
  assign n35 = n8 | n16 ;
  assign n36 = n34 & n35 ;
  assign n37 = n7 & n15 ;
  assign n38 = ~n37 ;
  assign n39 = n6 & n14 ;
  assign n40 = ~n39 ;
  assign n41 = n6 | n14 ;
  assign n42 = ~n41 ;
  assign n43 = n40 & n41 ;
  assign n44 = n39 | n42 ;
  assign n45 = n5 & n13 ;
  assign n46 = ~n45 ;
  assign n47 = n4 & n12 ;
  assign n48 = ~n47 ;
  assign n49 = n4 | n12 ;
  assign n50 = ~n49 ;
  assign n51 = n48 & n49 ;
  assign n52 = n47 | n50 ;
  assign n53 = n3 & n11 ;
  assign n54 = ~n53 ;
  assign n55 = n2 & n10 ;
  assign n56 = n27 | n28 ;
  assign n57 = n3 | n11 ;
  assign n58 = ~n57 ;
  assign n59 = n54 & n57 ;
  assign n60 = n53 | n58 ;
  assign n61 = n56 | n60 ;
  assign n62 = ( n3 & n11 ) | ( n3 & n55 ) | ( n11 & n55 ) ;
  assign n63 = ~n62 ;
  assign n64 = n52 | n63 ;
  assign n65 = ( n4 & n12 ) | ( n4 & n62 ) | ( n12 & n62 ) ;
  assign n66 = ~n65 ;
  assign n67 = n5 | n13 ;
  assign n68 = ~n67 ;
  assign n69 = n46 & n67 ;
  assign n70 = n45 | n68 ;
  assign n71 = n66 | n70 ;
  assign n72 = ( n5 & n13 ) | ( n5 & n65 ) | ( n13 & n65 ) ;
  assign n73 = ~n72 ;
  assign n74 = n44 | n73 ;
  assign n75 = ( n6 & n14 ) | ( n6 & n72 ) | ( n14 & n72 ) ;
  assign n76 = ~n75 ;
  assign n77 = n7 | n15 ;
  assign n78 = ~n77 ;
  assign n79 = n38 & n77 ;
  assign n80 = n37 | n78 ;
  assign n81 = n76 | n80 ;
  assign n82 = ( n7 & n15 ) | ( n7 & n75 ) | ( n15 & n75 ) ;
  assign n83 = n36 & n82 ;
  assign n84 = ~n83 ;
  assign n85 = ( n8 & n16 ) | ( n8 & n82 ) | ( n16 & n82 ) ;
  assign n86 = ~n85 ;
  assign n26 = ( n9 & n17 ) | ( n9 & n85 ) | ( n17 & n85 ) ;
  assign n87 = n55 | n59 ;
  assign n19 = n61 & n87 ;
  assign n88 = n51 | n62 ;
  assign n20 = n64 & n88 ;
  assign n89 = n65 | n69 ;
  assign n21 = n71 & n89 ;
  assign n90 = n43 | n72 ;
  assign n22 = n74 & n90 ;
  assign n91 = n75 | n79 ;
  assign n23 = n81 & n91 ;
  assign n92 = n36 | n82 ;
  assign n24 = n84 & n92 ;
  assign n93 = n30 & n31 ;
  assign n94 = n29 | n32 ;
  assign n95 = n85 & n94 ;
  assign n96 = n86 & n93 ;
  assign n25 = n95 | n96 ;
  assign n97 = n2 | n10 ;
  assign n18 = n56 & n97 ;
  assign po0 = n18 ;
  assign po1 = n19 ;
  assign po2 = n20 ;
  assign po3 = n21 ;
  assign po4 = n22 ;
  assign po5 = n23 ;
  assign po6 = n24 ;
  assign po7 = n25 ;
  assign po8 = n26 ;
endmodule
