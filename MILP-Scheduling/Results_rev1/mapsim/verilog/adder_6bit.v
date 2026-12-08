// converted from adder_6bit by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , po0 , po1 , po2 , po3 , po4 , po5 , po6 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 ;
  output po0 , po1 , po2 , po3 , po4 , po5 , po6 ;
  wire n22 , n23 , n24 , n25 , n26 , n27 , n28 , n29 , n30 , n31 , n32 , n33 ,
    n34 , n35 , n36 , n37 , n38 , n39 , n40 , n41 , n42 , n43 , n44 , n45 ,
    n46 , n47 , t0 , n48 , n49 , n50 , t1 , n51 , n52 , t2 , n53 , t3 ,
    n54 , t4 , n55 , t5 , n56 , n21 , n57 , n58 , n15 , n59 , t6 , n60 ,
    n16 , n61 , t7 , n62 , n17 , n63 , t8 , n64 , n65 , t9 , n66 , n18 ,
    n67 , n68 , n19 , n69 , t10 , n70 , n71 , t11 , n72 , n20 ;
  assign n22 = ~n14 & ~n8 ;
  assign n23 = ~n8 ;
  assign n24 = ~n14 ;
  assign n25 = ~n24 & ~n23 ;
  assign n26 = ~n7 ;
  assign n27 = ~n13 ;
  assign n28 = ~n27 & ~n26 ;
  assign n29 = ~n13 & ~n7 ;
  assign n30 = ~n29 & ~n28 ;
  assign n31 = ~n30 ;
  assign n32 = ~n12 & ~n6 ;
  assign n33 = ~n6 ;
  assign n34 = ~n12 ;
  assign n35 = ~n34 & ~n33 ;
  assign n36 = ~n5 ;
  assign n37 = ~n11 ;
  assign n38 = ~n37 & ~n36 ;
  assign n39 = ~n11 & ~n5 ;
  assign n40 = ~n4 ;
  assign n41 = ~n10 ;
  assign n42 = ~n41 & ~n40 ;
  assign n43 = ~n3 ;
  assign n44 = ~n9 ;
  assign n45 = ~n44 & ~n43 ;
  assign n46 = ~n2 ;
  assign n47 = ~n9 & ~n3 ;
  assign t0 = ~n47 & ~n45 ;
  assign n48 = t0 & ~n46 ;
  assign n49 = ~n48 & ~n45 ;
  assign n50 = ~n10 & ~n4 ;
  assign t1 = ~n50 & ~n49 ;
  assign n51 = t1 & ~n42 ;
  assign n52 = ~n51 & ~n42 ;
  assign t2 = ~n52 & ~n39 ;
  assign n53 = t2 & ~n38 ;
  assign t3 = ~n53 & ~n38 ;
  assign n54 = t3 & ~n35 ;
  assign t4 = ~n54 & ~n32 ;
  assign n55 = t4 & ~n31 ;
  assign t5 = ~n55 & ~n28 ;
  assign n56 = t5 & ~n25 ;
  assign n21 = ~n56 & ~n22 ;
  assign n57 = ~n47 & ~n45 ;
  assign n58 = ~n57 & ~n2 ;
  assign n15 = ~n58 & ~n48 ;
  assign n59 = ~n50 & ~n42 ;
  assign t6 = ~n59 & ~n48 ;
  assign n60 = t6 & ~n45 ;
  assign n16 = ~n60 & ~n51 ;
  assign n61 = ~n39 & ~n38 ;
  assign t7 = ~n51 & ~n42 ;
  assign n62 = t7 & ~n61 ;
  assign n17 = ~n62 & ~n53 ;
  assign n63 = ~n32 & ~n35 ;
  assign t8 = ~n63 & ~n53 ;
  assign n64 = t8 & ~n38 ;
  assign n65 = ~n53 & ~n38 ;
  assign t9 = ~n65 & ~n32 ;
  assign n66 = t9 & ~n35 ;
  assign n18 = ~n66 & ~n64 ;
  assign n67 = ~n54 & ~n32 ;
  assign n68 = ~n67 & ~n30 ;
  assign n19 = ~n68 & ~n55 ;
  assign n69 = ~n22 & ~n25 ;
  assign t10 = ~n69 & ~n55 ;
  assign n70 = t10 & ~n28 ;
  assign n71 = ~n55 & ~n28 ;
  assign t11 = ~n71 & ~n22 ;
  assign n72 = t11 & ~n25 ;
  assign n20 = ~n72 & ~n70 ;
  assign po0 = n15 ;
  assign po1 = n16 ;
  assign po2 = n17 ;
  assign po3 = n18 ;
  assign po4 = n19 ;
  assign po5 = n20 ;
  assign po6 = n21 ;
endmodule
